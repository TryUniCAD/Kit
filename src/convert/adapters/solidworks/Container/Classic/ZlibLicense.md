# Classic compression attribution

Kit's optional encoder is an independently written Python implementation of the level-one behavior in [zlib 1.3.1](https://github.com/madler/zlib/tree/v1.3.1). It follows the matching and tree decisions in [deflate.c](https://github.com/madler/zlib/blob/v1.3.1/deflate.c) and [trees.c](https://github.com/madler/zlib/blob/v1.3.1/trees.c). It is an altered implementation for this package. The original zlib project did not author this Python encoder.

[Upstream license](https://github.com/madler/zlib/blob/v1.3.1/LICENSE)

```text
Copyright notice:

 (C) 1995-2022 Jean-loup Gailly and Mark Adler

  This software is provided 'as-is', without any express or implied
  warranty.  In no event will the authors be held liable for any damages
  arising from the use of this software.

  Permission is granted to anyone to use this software for any purpose,
  including commercial applications, and to alter it and redistribute it
  freely, subject to the following restrictions:

  1. The origin of this software must not be misrepresented; you must not
     claim that you wrote the original software. If you use this software
     in a product, an acknowledgment in the product documentation would be
     appreciated but is not required.
  2. Altered source versions must be plainly marked as such, and must not be
     misrepresented as being the original software.
  3. This notice may not be removed or altered from any source distribution.

  Jean-loup Gailly        Mark Adler
  jloup@gzip.org          madler@alumni.caltech.edu
```

## Quick compression attribution

Kit's optional quick encoder is an independently written, altered Python implementation of level-one behavior in [zlib-ng 2.2.4](https://github.com/zlib-ng/zlib-ng/tree/2.2.4). The upstream authors did not write the Python implementation.

[Quick strategy](https://github.com/zlib-ng/zlib-ng/blob/2.2.4/deflate_quick.c) copyright (C) 2013 Intel Corporation. All rights reserved. Authors Wajdi Feghali, Jim Guilford, Vinodh Gopal, Erdinc Ozturk and Jim Kukunas. Portions are copyright (C) 2016 12Sided Technology, LLC. Author Phil Vachon.

[Upstream license](https://github.com/zlib-ng/zlib-ng/blob/2.2.4/LICENSE.md)

```text
(C) 1995-2024 Jean-loup Gailly and Mark Adler

This software is provided 'as-is', without any express or implied
warranty. In no event will the authors be held liable for any damages
arising from the use of this software.

Permission is granted to anyone to use this software for any purpose,
including commercial applications, and to alter it and redistribute it
freely, subject to the following restrictions:

1. The origin of this software must not be misrepresented; you must not
   claim that you wrote the original software. If you use this software
   in a product, an acknowledgment in the product documentation would be
   appreciated but is not required.

2. Altered source versions must be plainly marked as such, and must not be
   misrepresented as being the original software.

3. This notice may not be removed or altered from any source distribution.
```
