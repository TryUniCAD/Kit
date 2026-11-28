const { rootCertificates } = require("node:tls");

if (!rootCertificates.length)
  throw new Error("The pinned runtime has no certificate authorities");
process.stdout.write(rootCertificates.join("\n") + "\n");
