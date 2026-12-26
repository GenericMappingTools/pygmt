# PyGMT authorship guidelines

First of all, we are deeply thankful to everyone who has helped to make PyGMT what it
is today. Our goal for this document is to establish guidelines for giving credit to
contributors for their work. To do so, we will attempt to define:

- Fair and diverse ways of providing recognition for contributors' efforts.
- Define _contributions_ in a broad way: writing code and/or documentation, providing
  ideas, fostering the community, etc.

The following are the ways in which individuals who have contributed will be recognized.

> **Notes**:
>
> 1. These policies are not set in stone and may be changed to accommodate the growth of
>    the project or the preferences of the community.
> 2. Authorship and contributor recognition apply to human contributors. Bots, automated
>    accounts, and AI tools are not considered as authors. If these tools assist with a
>    contribution, the recognized author is the human who reviews and submits the work.

## The `AUTHORS.md` file

The `AUTHORS.md` file lists PyGMT Developers. Anyone who has contributed a pull request
to the project is welcome to add themselves to the file. This file lives in the
repository and is packaged with distributions. This is an optional process.

## The PyGMT Team

[The PyGMT Team](https://github.com/GenericMappingTools/pygmt/blob/main/doc/team.md) is
a group of individuals who maintain the PyGMT project, make decisions about the
direction of the project, and manage release cycles. The team also includes
distinguished contributors who have made significant contributions to the project in
many ways in the project's history.

## Changelog for each release

Every time we make a release, everyone who has made a contribution (commits or PR
reviews) to the repository since the previous release will be mentioned in the changelog.
If their full name is available on GitHub, we will use it. Otherwise, we will use the
GitHub handle. This is a way of saying "Thank you".

## Authorship on Zenodo archives of releases

Anyone who has contributed to the repository (i.e., appears on `git log`) will be
invited to be an author on the Zenodo archive of new releases.

To be included as an author, you *must* add the following to the `AUTHORS.md` file of
the repository:

1. Full name (and a link to your website or GitHub page)
2. [ORCID](https://orcid.org) (optional)
3. Affiliation (if omitted, we will use "Unaffiliated")

The order of authors will be defined by the number of contributions (including commits
and PR reviews) to the repository
(`git shortlog -sne --group=author --group=trailer:co-authored-by`).
The order can also be changed on a case-by-case basis. The most common reasons for
case-by-case changes are contributions to the PyGMT project that do not relate to
commit numbers, including developing PyGMT lessons such as the
[ROSES unit](https://www.youtube.com/watch?v=SSIGJEe0BIk), organizing workshops/sprints
such as the [AGU24 Workshop](https://github.com/GenericMappingTools/agu24workshop) or
2020 and 2021 SciPy sprints, writing grants/proposals to support PyGMT, and team
programming efforts (including reviewing PRs).

If you have contributed and do not wish to be included in Zenodo archives, there are a
few options:

1. Don't add yourself to `AUTHORS.md`
2. Remove yourself from `AUTHORS.md`
3. Indicate next to your name on `AUTHORS.md` that you do not wish to be included with
   something like `(not included in Zenodo)`.

Note that authors included in the Zenodo archive will also have their name listed in the
`CITATION.cff` file. This is a machine (and human) readable file that enables people to
cite the PyGMT software easily, and the file will be updated by the PyGMT maintainers
each time a new release is made.

## Scientific publications (papers)

We aim to write academic papers for most of our software packages. Ideally, we will
publish updated papers for major changes or significant new components of the package.

To be included as an author on the paper, you *must* satisfy the following criteria:

1. Have made multiple and regular contributions to the repository, or the GMT repository,
   in numerous facets, such as wrapping functions, testing, and/or writing documentation.
2. Have made non-coding contributions, including project administration and decision
   making.
3. Have participated in the writing and reviewing of the paper.
4. Add your full name, affiliation, and (optionally) ORCID to the paper. These can be
   submitted on pull requests to the corresponding paper repository.
5. Write and/or read and review the manuscript in a timely manner and provide comments
   on the paper (even if it's just an "OK", but preferably more).

The order of authors will be defined by the number of commits made since the previous
major release that has an associated paper
(`git shortlog vX.Y.Z..HEAD -sne --group=author --group=trailer:co-authored-by`).
The order of any author who hasn't made any commits will be decided by all authors. The
order can also be changed on a case-by-case basis.

## Talks, posters, and workshops

If you are preparing a talk, poster, or workshop about PyGMT, we recommend sharing
your draft abstract or proposal with the PyGMT Developers before the submission
deadline. Invite those interested in contributing to review the draft and opt in as
co-authors. We followed this approach for the [PyGMT talk](doc/presentations.md)
and the [GMT/PyGMT workshop](https://www.generic-mapping-tools.org/agu24workshop/)
at AGU24.

Everyone is welcome to teach PyGMT. You can run a tutorial or workshop independently
of the PyGMT Developers. Please see [Citing PyGMT](doc/citing.md) for guidance on
crediting the software in your teaching materials.
