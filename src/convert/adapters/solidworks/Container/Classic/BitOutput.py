from dataclasses import dataclass as DataClass


# adjacent blocks can share the last byte so only stored data and stream termination align it
@DataClass(slots=True)
class BitOutput:
    Buffer: bytearray
    Pending: int = 0
    Count: int = 0

    # raw values enter from the low end and complete bytes leave in increasing address order
    def WriteBitsMut(self, Value: int, Width: int) -> None:
        self.Pending |= Value << self.Count
        self.Count += Width
        while self.Count >= 8:
            self.Buffer.append(self.Pending & 255)
            self.Pending >>= 8
            self.Count -= 8

    # padding belongs only to a byte boundary chosen by the enclosing block writer
    def AlignMut(self) -> None:
        self.WriteBitsMut(0, (-self.Count) % 8)
