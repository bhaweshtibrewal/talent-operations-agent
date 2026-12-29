# Roles on demand, by measured use

Every installed role's description loads into the agent's starting context on every step, whether the role runs or
not. A large roster of mostly idle roles is a constant cost.

1. **Measure.** Count which roles actually ran over a window (default 21 days) from run logs or task tags. In a
   typical team only a minority of roles run in a given month.
2. **Keep the used ones installed.** The rule is configurable (`keep_rule`, default: at least one run in the window).
3. **Park the rest as files.** Move each parked role's file, unchanged, to a parked folder. Record the
   one-command reinstall (for example the validator's install step with `--dry-run` first).
4. **Suggest by match, not by load.** A small matcher (a prompt hook or a script) compares each message with role
   titles and descriptions and suggests at most two roles. Nothing loads until a role is needed.
5. **Review monthly** with Head of People Agent: a parked role that was asked for twice comes back; an installed role
   that went quiet is parked.
