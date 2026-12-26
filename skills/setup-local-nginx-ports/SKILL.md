---
name: setup-local-nginx-ports
description: Assign project-local development ports and configure their nginx routes, or save proposed nginx changes when installation is unavailable. Use when setting, changing, or isolating local ports for a project or worktree, including from an nginx configuration repository.
---

# Set up local nginx ports

Keep actual port assignments in ignored, directory-local build configuration.
Use the project's normal startup commands. Generate `AGENTS.local.md` as a
description of the configuration, rather than a second source of truth. Keep
project build changes small and free of personal paths and chosen local port
values. Nginx route files follow the user's configuration repository conventions.

## Manage existing site and route selections

When the configuration checkout provides a local launcher for this skill's
`nginx-config/config` executable, follow that checkout's installation and
usage instructions. The launcher discovers sites at
`nginx/sites-available/SITE.conf` and configurable routes at
`nginx/sites-available/SITE-route/NAME.config`.

For a configurable route, place its Nginx `location` blocks in the owning
site's route directory. Inside that site's `server` block, include the
absolute path to `nginx/sites-enabled/SITE-route/*.config`. The launcher
toggles entries by creating or removing matching symlinks under
`nginx/sites-enabled/`. Run the launcher's `list` command to verify discovery.
Use `enable route SITE/NAME` or `disable route SITE/NAME` to change route
selection, and `enable site SITE` or `disable site SITE` for sites. Keep
definitions under version control and enabled links local.

## Discover the project

Resolve the target project before making project changes. Use an explicitly
provided project path; otherwise use the current project when it is clearly the
service being configured. This skill can also be invoked from the directory
holding nginx or machine configuration. In that case, if no target project was
specified, ask which project or worktree to set up and wait for the answer.
Keep the configuration repository and target project distinct; write service
assignments and project documentation in the target checkout.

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

Read machine settings from `~/.config/setup-local-nginx-ports/config.toml`:

```toml
[nginx]
config = "/absolute/path/to/nginx.conf"
# Optional: directory where project site configuration files are maintained.
# sites_dir = "/absolute/path/to/sites-available"
# Optional: the prefix used by this nginx installation.
# prefix = "/absolute/path/to/nginx-prefix"
```

Look for nginx configuration using these settings and any location supplied in
the invocation. If the settings do not identify a readable configuration, ask
where the user's nginx settings or configuration repository live. Search the
provided location, identify the main configuration and relevant site files, and
wait for clarification if the active configuration cannot be established.
Never silently skip nginx inspection or assume an installation-specific path.

When all three paths are known, run the skill's
`scripts/configure-nginx.py --config <nginx.conf> --sites-dir <directory> --prefix <prefix>`
with Python 3. The helper owns the settings file format, preserves unrelated
settings, and saves a numbered backup only when a setting changes.

Save validated absolute configuration and site-directory paths, plus a needed
effective prefix, in the machine settings. Create the settings directory if
needed, preserve unrelated settings, and verify the save by reading it back.
If this settings-file save fails, report the file and reason and ask whether to
continue without remembering the location or cancel. Honor an existing explicit
choice to continue. This failure is separate from inability to edit nginx site
files, which has its own fallback below.

Honor an existing project-specific override if one is needed, keeping it in
ignored local configuration and documenting it in `AGENTS.local.md`.

Inspect the selected configuration and its effective includes, including nested
includes and glob patterns. Establish the effective runtime and configuration
prefixes from the installed nginx invocation and main configuration; relative
includes use nginx's configuration prefix, rather than each including file's
directory. Ask when resolution cannot be established.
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
that nginx routes to requires explaining the route impact and updating the
project's route consistently with the user's routing choices below.

## Check nginx edit access before assigning ports

Identify where a project route would be added and how it becomes included or
enabled. Inspect directory entries, ownership, permissions, and symlink targets
with tools such as `ls -ld` and `ls -l`. Check the actual site directory, existing
file if updating, and any directory or main configuration needed for enablement.
An accessible directory listing alone does not establish write access. When
practical, verify creation with a temporary file excluded from nginx include
patterns, then remove it. Preserve existing configuration during this check.

If adding or enabling the route is unavailable, warn before assigning ports or
changing project files that nginx configuration will not be edited. Explain the
blocked destination and reason, and ask the user to choose a writable location
for the proposed nginx file or patch, or cancel setup. Wait for their answer and
verify the chosen destination before continuing. Cancellation leaves project and
nginx files unchanged. Do not select a fallback location for the user or change
permissions to bypass the failure.

## Ask for nginx routing choices

Before writing routes, establish how the user wants the project exposed. Reuse
explicit choices already provided; ask for missing decisions together:

- Hostname and nginx listener, reusing an existing server block where appropriate.
- Public URL path and whether to preserve or strip its prefix for the backend.
- Which services should be proxied and their upstream bind addresses; keep
  internal or administrative listeners private unless explicitly requested.
- Relevant options such as existing TLS termination, forwarded headers,
  WebSocket support, and upload limits when the service needs them.

Offer concrete defaults based on the existing nginx conventions and project,
then wait for the user's routing choices. Resolve hostname, listener, or path
collisions before editing. Check that the app supports the chosen public path;
align its public URL, redirects, callbacks, and proxies with that route. If it
cannot support a prefix, explain and ask for a supported route.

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

## Write or save the nginx changes

Build the route from the chosen ports and routing options. When edit access is
available, add or update the project's site file and required include or
enablement link, following existing conventions and preserving unrelated routes.
The user's setup request and routing choices authorize these edits; avoid a
redundant approval prompt. Keep the change reviewable and avoid duplicate routes
on repeat runs. Recheck write failures at save time and use the same user-chosen
fallback-or-cancel flow if access has changed.

When using the fallback, write a complete proposed site file or an exact patch
to the user's chosen location, including the enablement steps still needed.
Leave installed nginx files unchanged and label the artifact as unapplied.

Validate installed changes with `nginx -t` and the correct configuration and
prefix. Revert only this run's nginx edits if they introduce a validation failure;
preserve the proposed change in the chosen fallback location after asking for
that location if needed. For fallback artifacts, check syntax in an isolated
configuration where practical; distinguish that from validating the installed
configuration. Report permission or environment gaps honestly. Reload nginx only
when the user has authorized reload and validation passes; otherwise report that
reload is pending.

Update the target project's ignored local settings and `AGENTS.local.md` with
the chosen ports, public URL, route options, nginx destination or fallback artifact,
and whether the route is installed, validated, and reloaded. Keep a proposed
public route distinct from the currently working direct local URL.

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

Apply these ignore rules before creating project-local artifacts, including a
fallback nginx file saved inside the target project. Nginx files in the user's
configuration repository follow that repository's tracking conventions.

Add this instruction to the applicable `AGENTS.md`, creating it if needed, without
duplicating an existing equivalent instruction:

> If `AGENTS.local.md` exists, read it for directory-specific development configuration.

Keep this pointer generic and tracked. Merge a clearly delimited local ports
section into `AGENTS.local.md`, preserving unrelated local instructions. Include:

- Services, assigned ports, and relevant local URLs.
- Configuration file paths relative to the project and the property for each service.
- Normal startup commands and any nginx backend relationships.
- Which nginx configuration was inspected and the validation actually completed.
- Public route choices, installed nginx files or unapplied artifact location,
  and validation and reload status.
- How to change assignments by invoking `setup-local-nginx-ports` again.

Refresh documentation from the build configuration on later runs. Keep personal
paths and actual assigned values in ignored project-local files, apart from the
nginx route files maintained under the user's configuration conventions.

## Verify completion

Confirm every generated project-local file is ignored with `git check-ignore -v -- <paths>`
and is absent from `git ls-files -- <paths>`. Inspect tracked diffs for leaked
assignments or personal paths. Check that repeated runs preserve valid settings
and do not duplicate documentation or ignore rules.

Use the project's smallest meaningful configuration or startup check to confirm
the normal build path consumes the chosen ports. When practical, start the
affected services and observe their bind addresses and dependent connections;
stop only processes started for this validation. Report checks that could not be
performed rather than claiming runtime success from configuration inspection.

Finish with the assignments, public route, local files, nginx edits or saved
proposal, and validation and reload status. Report any settings that could not
be persisted. Do not commit changes as part of this workflow.

## References

- [nginx command-line parameters](https://nginx.org/en/docs/switches.html)
- [Gradle build environment and properties](https://docs.gradle.org/current/userguide/build_environment.html)
