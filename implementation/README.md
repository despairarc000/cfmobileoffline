# Owner-local ELF metadata receipt

Scope: read-only exact retained APK, optional separately named existing same-native control. No game assets or code are copied, no file extracted, no APK or installed app altered. The executable code for the tool is our own small Python standard-library reader; source SHA-256 `0fcd4d2a402f4c9e7a750b5707777a069d4efc78e400432cae22d3368d1493b6`.

Use the pinned commit supplied with the delivery, retrieve only `implementation/collect_elf_layout.py` using your already-authorized GitHub CLI connection, verify its SHA-256, and run in Termux:

```sh
python3 -B collect_elf_layout.py "$HOME/storage/shared/cfmobileoffline/cf.apk" --reported-page-size 4096
```

If you know the exact path of the previously successful separately named control, append `--control /path/to/existing-control.apk`. This measures its digest, exact original native member identity and ZIP offsets, not signatures or complete package equivalence. Do not supply a new or modified APK. No signing password. More than one streaming read of each input is necessary for source verification; the tool does not make a second archive or require disk space for extraction. Send only JSON output, never APKs or libraries.

The receipt includes actual file/memory segment extents, mapped PHDR, 4KiB geometry, original metadata headers, bounded exception-index start-address metadata, and the existing named liblog import relocation. The old historical E3 archive provides an independently authored previous geometry record, not proof of the present on-device file. Some original data may not match the narrowly supported metadata encoding; such components remain **unresolved** or the input is refused. Neither an ordinary import relocation nor existing unwind metadata establishes execution of a newly linked wrapper. No diagnostic integration is authorized by this receipt.

Android ELF mapping and ZIP entry alignment are different. Stored native members with nonzero page residues are not demonstrated direct-mmap compatible. No assertion about extraction settings, actual loader/ABI, signed certificate, 16KiB support or gameplay follows from this receipt. The supplied page argument is owner reported, not independently probed.

## Automated evidence (host only)

```sh
python3 -B -m unittest discover -s implementation/tests -p test_collect_elf_layout.py -v
```

32/32 cases passed on Linux Python 3.12. One test uses zero-filled synthetic bytes and only the historical E3 header geometry to check the previous computation (disjoint rounded VM pages despite shared original file-page boundary); no vendor data. The other fixtures are entirely fictional ELF32/ZIP input. Real APK/native execution, actual owner receipt, signing, installation and game behavior are all untested by this branch. Reference: [historical E3 documented geometry](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/experiments/TEAM_MELEE_CHASE_E3_RESULTS.md). Primary Android documentation: [Bionic program-header loader](https://android.googlesource.com/platform/bionic/+/android16-release/linker/linker_phdr.cpp), [zipalign](https://developer.android.com/tools/zipalign).
