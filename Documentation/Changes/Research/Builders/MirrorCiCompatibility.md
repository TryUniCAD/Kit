# Mirror delivery CI compatibility

This old-stack delivery carries the exact accepted `CodeqlPullRequest.yml` from main revision `32d8c3821b75b0e9fafede72fca0f4ab6b4b735e`, blob `b93a1bb8f213cb967b52ce32153b53d3971c82e5`. It adds only the corresponding required/optional workflow registration to the existing CI allowlist. Every prior allowlist byte and queue requirement remains present.

The trusted selector and analysis tools continue loading from trusted main; no classification, security exemption, threshold or policy gate is relaxed. The workflow source SHA256 is `baa9900ab896bfd5250c9f004fea0a134cabc946ed8b36eecb4ba203ec62476a`. Current-head remote CI remains required; local compiler/native evidence does not substitute for it or queue acceptance.
