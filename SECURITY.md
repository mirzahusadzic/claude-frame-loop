# Security

frame-loop decides what leaves the machine for each reading, as [the trust page](docs/trust.md) lists. Report a way to make it send more than that, such as code, a secret or a private name, through a private security advisory on GitHub, not a public issue.

---

### In scope

- A reading that sends a diff, a secret, a line read from outside the project, or a private name it should have refused or masked.
- A model that trains on what it is sent, reached by any reading.
- A change to a frame file, to your approvals or to the switch that the tool does not tell you of.
