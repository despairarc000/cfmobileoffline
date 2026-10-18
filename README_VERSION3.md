# Version 3 implementation branch

This branch is the bot-behavior implementation workspace modeled after the AtlasGBA versioned implementation branches.

## What is included

- Existing recovered IL2CPP/ARM32 analysis.
- Bot, movement, camera, damage, and death research.
- A read-only Frida movement trace.
- A guarded Termux patch injector using exact-byte checks.
- A versioned knowledge vault and adaptive-bot implementation checklist.

## What is not included

- No APK or vendor binary payload.
- No private signing keystore.
- No claim that an adaptive AI has already been integrated.
- No blind patch for strafing, ducking, or NavMesh recovery.

## Near-term milestone

Use a compatible device trace or carefully controlled test observations to identify one reliable movement failure. Then implement one bounded native change that reuses the original Unity APIs, test it against the same scenario, and record the result in the vault.
