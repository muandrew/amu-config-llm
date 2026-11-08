---
name: setup-local-ports
description: Configure directory-specific development service ports through a project's native build tooling, check local listeners and nginx conflicts, and document assignments in ignored AGENTS.local.md. Use when setting, changing, or isolating local ports for a project or worktree.
---

# Set up local ports

Keep actual port assignments in ignored, directory-local build configuration.
Use the project's normal startup commands. Generate `AGENTS.local.md` as a
description of the configuration, rather than a second source of truth. Keep
tracked changes small and free of personal paths and chosen local port values.

## Discover the project

Read applicable `AGENTS.md` files and any existing `AGENTS.local.md`. Inspect Git
status, build files, startup tasks, and existing local configuration conventions.
Identify services, host port mappings, and dependent URLs, proxies, callbacks,
health checks, and development tooling that must agree on the assignments.
Preserve unrelated settings and existing valid assignments on repeat runs.

Treat each checkout or worktree as its own configuration scope. Store service
assignments inside that directory, never in machine-wide build properties or
global shell exports. Use explicit user-selected ports when supplied; otherwise
select distinct available unprivileged ports suitable for the services.

## Require nginx configuration

Read machine settings from `~/.config/setup-local-ports/config.toml`:

```toml
[nginx]
config = "/absolute/path/to/nginx.conf"
# Optional: the prefix used by this nginx installation.
# prefix = "/absolute/path/to/nginx-prefix"
```

If the file or `nginx.config` setting is missing, ask the user to provide the
nginx configuration path and wait for their answer before assigning or validating
ports. Explain that nginx inspection is required. Validate that the supplied path
is a readable file, then save its absolute path in the machine settings while
preserving unrelated settings. An invalid saved path also requires correction;
never silently skip nginx inspection or assume an installation-specific path.

Honor an existing project-specific override if one is needed, keeping it in
ignored local configuration and documenting it in `AGENTS.local.md`.

Inspect the selected configuration and its effective includes, including nested
includes and glob patterns. Resolve relative paths using nginx's effective
prefix, not an assumed directory beside the including file. Consult the installed
nginx invocation or ask for the prefix when it cannot be established.
`nginx -T -c <config>` with the appropriate `-p <prefix>` can expose the effective
configuration when available; it tests configuration and may fail on permissions
or referenced files. Keep full configuration dumps out of tracked artifacts and
user-facing output. Reading includes directly is also acceptable when complete.

Identify port reservations from `listen` directives and local backend destinations
such as upstream `server` entries and `proxy_pass`, including applicable stream,
FastCGI, gRPC, and other backend directives. Account for implicit default ports,
IPv4/IPv6 addresses, and TCP/UDP where relevant. Ignore comments, Unix sockets,
and ports belonging solely to remote hosts. Resolve upstream names and variables
where possible. Unreadable includes, ambiguous destinations, or unresolved dynamic
ports leave the check incomplete: explain the gap and resolve it with the user
before claiming conflict-free assignments.

Reserve nginx listener ports and ports assigned to other local backends even if
nginx or those backends are stopped. An nginx backend clearly belonging to this
project can corroborate an existing assignment; record the relationship rather
than reallocating it. Ask when ownership is ambiguous. Changing an assignment
that nginx routes to requires explaining the route impact; nginx edits or reloads
require a separate user request.

## Check and assign ports

Inspect active local listeners with available platform tools, covering IPv4,
IPv6, and relevant protocols. Compare candidates against nginx reservations and
the other project assignments. An existing listener verified as this project's
service may retain its assignment. Report conflicting owners when identifiable;
keep unrelated processes running. If a requested port conflicts, explain the
conflict and ask for an alternative rather than silently substituting a value.

Availability is a point-in-time check, not a reservation. Recheck near validation
and report bind failures accurately.

## Integrate with native build configuration

Prefer an existing supported local override mechanism. If none exists, add the
smallest optional local-file loader to the build or service configuration. Normal
startup commands must consume the values without an extra launcher or manually
exported environment variables. Preserve normal defaults when local files are
absent so other developers and CI continue to work.

For Gradle, inspect the project's DSL, plugins, and tasks before choosing property
names. Reuse directory-local properties where supported. If `gradle.properties`
is tracked, keep it tracked and store assignments in a separate ignored properties
file with a minimal optional loader. A custom file such as
`gradle-local.properties` needs explicit loading; Gradle does not automatically
load an arbitrary local properties filename. Connect values to the tasks or
runtime configuration that actually bind the services, including dependent URLs.
Preserve the project's explicit command-line override conventions and verify
effective precedence. Never store these assignments in `~/.gradle/gradle.properties`.

Apply the same principle to other build systems rather than imposing a universal
environment file. For containers, change host mappings when sufficient and retain
internal service ports. Trace how values reach each service; a property that is
written but never consumed is unfinished work.

## Ignore and document local files

Before writing project-local files, add precise entries to the repository's
applicable `.gitignore` for `AGENTS.local.md` and every local configuration or
generated local artifact this workflow creates. Use `.gitignore`, not merely
`.git/info/exclude` or a global ignore rule. Prefer directory-anchored entries
where appropriate to avoid hiding unrelated files. Machine settings stay outside
the repository; if that path happens to be inside a checkout, ensure it is ignored
there too. An ignored filename that is already tracked remains tracked: preserve
its content, explain the issue, and obtain direction before untracking it. Never
put local values into a tracked file as a workaround.

Add this instruction to the applicable `AGENTS.md`, creating it if needed, without
duplicating an existing equivalent instruction:

> If `AGENTS.local.md` exists, read it for directory-specific development configuration.

Keep this pointer generic and tracked. Merge a clearly delimited local ports
section into `AGENTS.local.md`, preserving unrelated local instructions. Include:

- Services, assigned ports, and relevant local URLs.
- Configuration file paths relative to the project and the property for each service.
- Normal startup commands and any nginx backend relationships.
- Which nginx configuration was inspected and the validation actually completed.
- How to change assignments by invoking `setup-local-ports` again.

Refresh documentation from the build configuration on later runs. Keep personal
paths and actual assigned values confined to ignored local files.

## Verify completion

Confirm every generated local file is ignored with `git check-ignore -v -- <paths>`
and is absent from `git ls-files -- <paths>`. Inspect tracked diffs for leaked
assignments or personal paths. Check that repeated runs preserve valid settings
and do not duplicate documentation or ignore rules.

Use the project's smallest meaningful configuration or startup check to confirm
the normal build path consumes the chosen ports. When practical, start the
affected services and observe their bind addresses and dependent connections;
stop only processes started for this validation. Report checks that could not be
performed rather than claiming runtime success from configuration inspection.

Finish with the assignments, local files, minimal tracked changes, and validation
results. Do not commit local configuration or change nginx as part of this workflow.

## References

- [nginx command-line parameters](https://nginx.org/en/docs/switches.html)
- [Gradle build environment and properties](https://docs.gradle.org/current/userguide/build_environment.html)
