from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(slots=True)
class DownloadOptions:
    directory: str = ""
    config_path: str = ""
    archive_path: str = ""
    simulate: bool = False
    write_metadata: bool = False
    skip_config: bool = False
    quiet: bool = False
    verbose: bool = False
    get_urls: bool = False
    dump_json: bool = False
    write_tags: bool = False
    write_pages: bool = False
    no_part: bool = False
    no_download: bool = False
    error_file: str = ""
    write_log: str = ""
    retries: str = ""
    sleep_interval: str = ""
    limit_rate: str = ""
    use_netrc: bool = False
    cookies_path: str = ""
    username: str = ""
    password: str = ""
    oauth_token: str = ""
    headers: List[str] = field(default_factory=list)
    extra_args: List[str] = field(default_factory=list)

    def to_args(self) -> List[str]:
        args: List[str] = []
        if self.directory:
            args.extend(["--directory", self.directory])
        if self.config_path:
            args.extend(["--config", self.config_path])
        if self.archive_path:
            args.extend(["--download-archive", self.archive_path])
        if self.simulate:
            args.append("--simulate")
        if self.write_metadata:
            args.append("--write-metadata")
        if self.skip_config:
            args.append("--ignore-config")
        if self.quiet:
            args.append("--quiet")
        if self.verbose:
            args.append("--verbose")
        if self.get_urls:
            args.append("--get-urls")
        if self.dump_json:
            args.append("--dump-json")
        if self.write_tags:
            args.append("--write-tags")
        if self.write_pages:
            args.append("--write-pages")
        if self.no_part:
            args.append("--no-part")
        if self.no_download:
            args.append("--no-download")
        if self.error_file:
            args.extend(["--error-file", self.error_file])
        if self.write_log:
            args.extend(["--write-log", self.write_log])
        if self.retries:
            args.extend(["--retries", str(self.retries)])
        if self.sleep_interval:
            args.extend(["--sleep", str(self.sleep_interval)])
        if self.limit_rate:
            args.extend(["--limit-rate", str(self.limit_rate)])
        if self.use_netrc:
            args.append("--netrc")
        if self.cookies_path:
            args.extend(["--cookies", self.cookies_path])
        if self.username:
            args.extend(["--username", self.username])
        if self.password:
            args.extend(["--password", self.password])
        if self.oauth_token:
            args.extend(["--oauth-token", self.oauth_token])
        for header in self.headers:
            if header:
                args.extend(["--header", header])
        args.extend(self.extra_args)
        return args

    def clone(self) -> "DownloadOptions":
        return DownloadOptions(
            directory=self.directory,
            config_path=self.config_path,
            archive_path=self.archive_path,
            simulate=self.simulate,
            write_metadata=self.write_metadata,
            skip_config=self.skip_config,
            quiet=self.quiet,
            verbose=self.verbose,
            get_urls=self.get_urls,
            dump_json=self.dump_json,
            write_tags=self.write_tags,
            write_pages=self.write_pages,
            no_part=self.no_part,
            no_download=self.no_download,
            error_file=self.error_file,
            write_log=self.write_log,
            retries=self.retries,
            sleep_interval=self.sleep_interval,
            limit_rate=self.limit_rate,
            use_netrc=self.use_netrc,
            cookies_path=self.cookies_path,
            username=self.username,
            password=self.password,
            oauth_token=self.oauth_token,
            headers=list(self.headers),
            extra_args=list(self.extra_args),
        )
