# Termux patch area

`grai_patch.json` contains exact-byte, build-specific parameter edits. `inject_grai_patch.sh` refuses unexpected original bytes, patches only `lib/armeabi-v7a/libil2cpp.so`, repairs the known archive metadata issue, and signs a new private test APK. `README.md` contains the phone workflow.

Do not add strafing, ducking, camera, or path-recovery edits here until the relevant native method and original byte context are mapped. Keep each experiment independently switchable and do not overwrite the original APK.
