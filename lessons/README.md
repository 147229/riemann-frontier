# Lessons, not dead code

When an implementation fails and a replacement is verified, delete the failed implementation. Git history retains recovery. Add a short lesson only when it can prevent another Agent from repeating the mistake.

Use one file per failure mechanism:

```markdown
# Short mechanism name

- Context:
- Symptom:
- Root cause:
- Evidence that isolated it:
- Fix principle:
- Regression check:
- Scope limits:
```

Do not paste full old implementations, raw Agent transcripts, or large logs here. Link the fixing commit and compact evidence instead.
