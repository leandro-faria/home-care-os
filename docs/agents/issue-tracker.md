# GitHub Issues

Use `leandro-faria/home-care-os` for specs and tickets. Verify the target with `gh repo view --json nameWithOwner`. Public issues must use fictional examples only.

- Read the ticket, parent spec, comments and open blockers before starting.
- Agree on observable tests before publishing a spec. Review ticket scope and dependencies with the user before publishing tickets.
- Publish a spec as a parent issue and each approved, independently testable behavior as a sub-issue. Use native blocking links where available. Otherwise record `Part of #N` and `Blocked by #N` in the body.
- Add published issues to the [Home Care OS board](https://github.com/users/leandro-faria/projects/2/views/2) with `gh project item-add 2 --owner leandro-faria --url <issue-url>`. Set Status to Todo. Move work to In Progress when started and Done after acceptance.
- Only start an approved ticket with no open blockers. Leave parent issues open when completing a child.

PRs as a request surface: no.
