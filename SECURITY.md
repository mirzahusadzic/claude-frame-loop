# Security

frame-loop decides what leaves the machine for each review, as [the trust page](docs/trust.md) lists. Report a way to make it send more than that, such as a test, a secret or a file it should leave out, through a private security advisory on GitHub, not a public issue.

---

### In scope

- A review that sends a secret it should have cut, a file it should have left out, or a line read from outside the project.
- A review that reaches a model or a service other than through your own `claude` command, or through the model router
  on your computer where you chose one of its models.
- A change to your approvals or to the switch that the tool does not tell you of, or one to a frame file that it does
  not tell the agent of.
