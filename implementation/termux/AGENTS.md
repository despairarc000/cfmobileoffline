# Termux APK implementation area

Do not start by downloading a new 1 GB APK for every edit. Preserve the user’s original `cf.apk`, copy only the native entry or other planned file into a temporary working area, apply guarded changes, rebuild a new complete APK, and sign it with the local test keystore.

Codex may create or update the injector here only after `TECHNICAL_PLAN.md` and the relevant native/asset mapping justify the change. Every patch must verify the input build and expected bytes, refuse mismatches, never overwrite the original, and report APK/native hashes. `jarsigner` signs the complete APK; it does not install a loose `.so`.
