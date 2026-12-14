# Elementary OS experience for Gentoo

## Installing the overlay

### Manually

To install this overlay using Portage's built-in repos.conf mechanism, be sure the repos.conf directory exists:
> `mkdir -p /etc/portage/repos.conf`

Then get the elementary.conf file from the base of this repository:
> `wget https://raw.githubusercontent.com/pimvullers/elementary/master/elementary.conf -O /etc/portage/repos.conf/elementary.conf`

Finally use `emaint` to sync the repo:
> `emaint sync -r elementary`

### Using eselect

To install this overlay using eselect ([app-eselect/eselect-repository](https://packages.gentoo.org/packages/app-eselect/eselect-repository)) run the following command:
> `eselect repository enable elementary`

Then use `emaint` to sync the repo:
> `emaint sync -r elementary`

## Installing the Pantheon desktop environment

Install the meta package to pull in the Pantheon desktop environment (you can tweak using USE flags):
> `emerge -va pantheon-meta`

The `minimal` USE flag is enabled by default, so the default install omits the optional desktop applications. To include them, disable `minimal`:
> `USE="-minimal" emerge -va pantheon-meta`

## Checking upstream GitHub releases

Run `python3 scripts/check_github_releases.py` to compare packaged ebuild
versions with the latest stable GitHub Releases. The Markdown report is printed
to stdout; pass `--output path/to/report.md` to save it to a file.

## Reporting bugs/issues

For installation issues, and Gentoo integration problems, please use this repository's [issues page](https://github.com/pimvullers/elementary/issues).

For other issues, please report them in the [upstream repositories](https://github.com/elementary/).
