from concurrent.futures import ThreadPoolExecutor, TimeoutError
import json
import os
import signal
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryFile

MAX_FRAME_BYTES = 8 * 1024 * 1024


class SolidworksReadClient:
    def __init__(self, root, *, manifest=None, timeout=1200, inference_root=None, on_process=None, on_close=None):
        self.root = Path(root).resolve()
        self.manifest = manifest
        self.inference_root = inference_root
        self.timeout = timeout
        self.on_process = on_process
        self.on_close = on_close
        self.process = None
        self.executor = None
        self.errors = None
        self.ready = None
        self.requests = 0
        self.returncode = None
        self.reader_pid = None

    def __enter__(self):
        if self.process is not None or self.returncode is not None:
            raise ValueError('reader client already owns or has completed its session')
        self.errors = TemporaryFile()
        arguments = [sys.executable, '-B', str(self.root / 're/automation/SolidworksReader.py'), '--root', str(self.root), '--session']
        if self.manifest is not None:
            arguments.extend(('--manifest', str(self.manifest)))
        if self.inference_root is not None:
            arguments.extend(('--inference-root', str(self.inference_root)))
        self.executor = ThreadPoolExecutor(max_workers=1)
        try:
            if os.name == 'nt':
                from SolidworksWindowsReader import WindowsReaderProcess

                self.process = WindowsReaderProcess(arguments, self.root, self.errors)
            else:
                self.process = subprocess.Popen(arguments, cwd=self.root, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.errors, text=True, encoding='utf-8', bufsize=1, start_new_session=True)
            if self.on_process is not None:
                try:
                    self.on_process()
                except BaseException:
                    self.kill()
                    raise
            self.ready = self.receive()
            if self.ready.get('status') != 'ready' or self.ready.get('protocol') != 1 or self.ready.get('reader_initializations') != 1:
                raise ValueError('the SOLIDWORKS reader did not initialize its session protocol')
            return self
        except BaseException:
            self.close()
            raise

    def receive(self):
        if self.process is None or self.process.stdout is None or self.executor is None:
            raise ValueError('SOLIDWORKS reader session is not running')
        future = self.executor.submit(self.process.stdout.readline, MAX_FRAME_BYTES + 1)
        try:
            line = future.result(timeout=self.timeout)
        except TimeoutError:
            self.close()
            raise TimeoutError('SOLIDWORKS reader session response deadline expired') from None
        if not line or len(line.encode('utf-8')) > MAX_FRAME_BYTES:
            self.close()
            raise ValueError('SOLIDWORKS reader session ended without a bounded response')
        try:
            value = json.loads(line)
        except ValueError:
            self.close()
            raise ValueError('SOLIDWORKS reader returned an invalid response') from None
        pid = value.get('pid') if isinstance(value, dict) else None
        if self.reader_pid is None:
            owned = type(pid) is int and pid > 0
            if owned:
                owned = self.process.owns_pid(pid) if os.name == 'nt' else pid == self.process.pid
            if owned:
                self.reader_pid = pid
        else:
            owned = pid == self.reader_pid
        if not owned:
            self.close()
            raise ValueError('SOLIDWORKS reader response differs from its owned process')
        return value

    def decode(self, paths, output, *, manifest=None, configuration=None, batch=True):
        request = {'asset_paths': list(paths), 'output': str(Path(output).resolve()), 'batch': batch}
        if manifest is not None:
            request['manifest'] = str(manifest)
        if configuration is not None:
            request['configuration'] = configuration
        return self.request(request)

    def inference(self, session):
        if self.inference_root is None:
            raise ValueError('reader client has no owned inference scope')
        path = Path(session)
        if not path.is_absolute() or path.resolve(strict=True) != path or not path.is_relative_to(Path(self.inference_root).resolve(strict=True)):
            raise ValueError('inference session is outside its owned supervisor scope')
        from InferenceSession import read_session
        from time import time

        packet, _ = read_session(path)
        timeout = min(self.timeout, packet['stop_at'] - time())
        if timeout <= 0:
            raise ValueError('resident inference session deadline expired')
        previous, self.timeout = self.timeout, timeout
        try:
            return self.request({'inference_session': str(path)})
        finally:
            self.timeout = previous

    def request(self, request):
        if self.process is None or self.process.stdin is None or self.process.poll() is not None:
            raise ValueError('SOLIDWORKS reader session has stopped')
        self.requests += 1
        identity = str(self.requests)
        request = {**request, 'id': identity}
        encoded = json.dumps(request, ensure_ascii=False) + '\n'
        if len(encoded.encode('utf-8')) > MAX_FRAME_BYTES:
            raise ValueError('SOLIDWORKS reader request exceeds its line limit')
        self.send(encoded)
        response = self.receive()
        if response.get('id') != identity or response.get('reader_initializations') != 1:
            self.close()
            raise ValueError('SOLIDWORKS reader response differs from its request')
        if response.get('status') != 'ok':
            if response.get('fatal') is True:
                self.close()
            raise ValueError(response.get('error', 'SOLIDWORKS reader request failed'))
        result = response.get('result')
        if not isinstance(result, dict):
            self.close()
            raise ValueError('SOLIDWORKS reader response has no decode result')
        return result

    def send(self, encoded):
        stream = self.process.stdin

        def write():
            stream.write(encoded)
            stream.flush()

        future = self.executor.submit(write)
        try:
            future.result(timeout=self.timeout)
        except BaseException as error:
            self.kill()
            self.close()
            if isinstance(error, TimeoutError):
                raise TimeoutError('SOLIDWORKS reader session request deadline expired') from None
            raise

    def kill(self, process=None):
        process = self.process if process is None else process
        if process is None or process.poll() is not None:
            return
        if os.name == 'nt':
            process.kill()
        else:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                # The owned process group may exit before its kill signal is delivered.
                pass

    def close(self):
        if self.on_close is not None:
            self.on_close()
        process, self.process = self.process, None
        try:
            if process is not None:
                if process.stdin is not None:
                    try:
                        process.stdin.close()
                    except (OSError, BrokenPipeError):
                        # The owned child may already have exited or broken its input pipe.
                        pass
                try:
                    process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    self.kill(process)
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        self.kill(process)
                        process.wait(timeout=5)
                self.returncode = process.returncode
                if process.stdout is not None:
                    process.stdout.close()
                if os.name == 'nt':
                    process.release()
        finally:
            if self.executor is not None:
                self.executor.shutdown(wait=True, cancel_futures=True)
                self.executor = None
            if self.errors is not None:
                self.errors.close()
                self.errors = None

    def __exit__(self, kind, value, trace):
        self.close()
        if kind is None and self.returncode != 0:
            raise ValueError('SOLIDWORKS reader session failed during shutdown')
