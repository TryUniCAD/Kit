# Black exclusion expressions must match full path segments

The former exclusion expression `(examples|modules|re)/` also matched the end of `ReviewCloudflare/`.
Black therefore skipped project-owned Worker source and deployment process cases even when those paths were passed explicitly.

The expression now requires the beginning of a path or a slash before the excluded directory name.
Existing research, vendor and example exclusions retain their scope.
Worker formatting is verified with the same formatter without excluding its directory.
