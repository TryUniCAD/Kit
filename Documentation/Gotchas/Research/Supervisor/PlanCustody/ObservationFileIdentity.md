# A matching digest can belong to a replacement file

A path can refer to a different file between the initial standalone-file check and the hash operation. This can invalidate the duplicate and redirect checks even if the bytes match.

Check the opened descriptor against the original device, file number, size, modification time and link count. Repeat the check on the named path before publishing. Two synthetic process runs replaced the file with identical bytes at different boundaries and both refused publication.
