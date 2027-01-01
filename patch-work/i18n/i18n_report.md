# i18n Localization Report (`global-metadata.dat` v27 & `data.unity3d`)

## 1. Pinned Inputs & Summary Counts

- **Metadata file:** `assets/bin/Data/Managed/Metadata/global-metadata.dat` (IL2CPP v27, 3,550,160 bytes)
- **SHA-256 (verified):** `CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36`
- **Total string literals:** `6979` (6,979 entries; `non_utf8=0`, `overlapping_spans=0`, `internal_gaps=0`, `end_gap=0`)
- **Non-ASCII literals:** `355` (`221` CJK + `134` non-CJK non-ASCII)
- **Metadata identifier strings containing CJK (field/type names):** `66` (e.g. `机瞄动画`, `武器动画`, `枪口`, `火花`, `出生点`) — **DO NOT PATCH** (reflection/symbol names).

### CJK Literal Classification Breakdown

| Classification | Count | Applied by default? | Description |
|---|---:|:---:|---|
| `SAFE` | **104** | **Yes** | Verified player-facing UI / HUD / countdown / shop / toast / DayOfWeek strings |
| `SAFE_DEBUG` | **37** | No (`--include-debug`) | Developer `Debug.Log` / `LogError` / `print` / `OnGUI` test strings |
| `UNSAFE` | **80** | **Never** | `GameObject.Find`, `StartCoroutine`, `String.Contains`/`op_Equality`, tags, paths, weapon unlock keys, .NET/BCL tables, shared date tokens |
| **Total** | **221** | — | 100% of CJK literals in `global-metadata.dat` classified |

- **Patch footprint (default `SAFE` only):** `68` written in-place + `36` appended to expanded `stringLiteralData` (raw append ~`634` bytes before 4-byte alignment padding).
- **Non-CJK non-ASCII literals (134):** `132` are .NET `RegexCharClass` / `XmlCharType` / Arabic/Devanagari/Thai era tables (`UNSAFE` — DO NOT PATCH), and `2` are Unity input test strings with NBSP (`"OnMouseDown\u00a0response"`, `"OnMouseup\u00a0response"`).

## 2. `global-metadata.dat` v27 Variable-Length Patch Strategy

1. All 31 metadata sections are packed contiguously with 0-byte gaps and 4-byte alignment (`max_section_end == 3,550,160 == file_size`).
2. `stringLiteral` (`0x00000100`, 55,832 bytes) holds 6,979 `(uint32 length, uint32 dataIndex)` pairs indexing into `stringLiteralData` (`0x0000DB18`, 192,108 bytes).
3. Because English UTF-8 is often longer than Chinese UTF-8 (e.g. `"1秒后复活"` 13 B → `"Respawn in 1s"` 13 B fits in-place; `"关闭"` 6 B → `"Off"` 3 B fits in-place; `"永久"` 6 B → `"Permanent"` 9 B appends):
   - Shorter/equal entries are written **in-place** with trailing slot bytes zeroed and `length` updated.
   - Longer entries zero their original slot, **append** to the end of `stringLiteralData`, and update `(length, dataIndex)`.
   - `stringLiteralData` is padded with `0..3` NUL bytes so `delta % 4 == 0`.
   - All **29 downstream sections** (`string` through `exportedTypeDefinitions`) have their header offsets shifted by `+delta`, preserving canonical monotonic order, zero inter-section gaps, and 4-byte alignment.
   - IL2CPP v27 stores only indices or section-relative offsets inside sections — never absolute file offsets.
4. **Fail-closed safety:** `patch_metadata_i18n.py` verifies original SHA-256, header sanity/version, zero-corruption UTF-8 across all 6,979 literals, exact original `(offset, length, utf8_bytes)` for every patched entry, refuses in-place overwrite, and auto-verifies the written file.

## 3. High-Risk Internal CJK Literals Caught (Must NOT Patch)

| Index | Literal | Caller(s) | Why UNSAFE |
|---:|---|---|---|
| `995` | `AA-12-秘银` | `dengji$$tis` | Conservative UNSAFE: bare weapon name in dengji.tis (paired with dengji.set / PlayerPrefs unlock flow; verify before renaming) |
| `1492` | `Cop 357-秘银` | `dengji$$tis` | Conservative UNSAFE: bare weapon name in dengji.tis (paired with dengji.set / PlayerPrefs unlock flow; verify before renaming) |
| `1676` | `E:\素材\模型导出\` | `tu2d$$get_pathOutput` | Filesystem path passed to Directory.Exists / Directory.CreateDirectory in tu2d.get_pathOutput |
| `1698` | `EVO III - 秘银` | `dengji$$tis` | Conservative UNSAFE: bare weapon name in dengji.tis (paired with dengji.set / PlayerPrefs unlock flow; verify before renaming) |
| `2527` | `KAC-秘银` | `dengji$$tis` | Conservative UNSAFE: bare weapon name in dengji.tis (paired with dengji.set / PlayerPrefs unlock flow; verify before renaming) |
| `2610` | `M1216-秘银` | `dengji$$tis` | Conservative UNSAFE: bare weapon name in dengji.tis (paired with dengji.set / PlayerPrefs unlock flow; verify before renaming) |
| `6763` | `主角` | `killt$$kiddd` | Internal entity/role identifier '主角' in killt.kiddd (DO NOT PATCH) |
| `6771` | `传送终点1` | `tlss$$Start` | Scene object name passed to GameObject.Find in tlss.Start |
| `6777` | `出生点位` | `TD$$Start` | Scene object name passed to GameObject.Find in TD.Start |
| `6779` | `分` | `System.Globalization.DateTimeFormatInfo$$CreateTokenHashTable`, `System.Globalization.DateTimeFormatInfoScanner$$get_KnownWords`, `jie$$Start` (+1) | SHARED_WITH_DOTNET: used by DateTimeFormatInfo/DateTimeFormatInfoScanner AND zons/jie |
| `6788` | `图片导出-` | `tu2d$$ExportTxt2Ds` | Export filename prefix in tu2d.ExportTxt2Ds |
| `6812` | `幽灵猎手` | `sfai.<Reload>d__63$$MoveNext`, `sfais.<seai>d__48$$MoveNext` | Runtime match token passed to String.Contains in sfais.<seai>d__48 & sfai.<Reload>d__63 |
| `6827` | `拉枪` | `as1$$pcs`, `as1$$tutusss` | Coroutine name passed to MonoBehaviour.StartCoroutine in as1.pcs & as1.tutusss! |
| `6828` | `提示模块` | `jishiq.<kenss>d__14$$MoveNext` | Scene object name passed to GameObject.Find in jishiq.<kenss>d__14.MoveNext |
| `6834` | `斯泰尔-秘银` | `dengji$$tis` | Conservative UNSAFE: bare weapon name in dengji.tis (paired with dengji.set / PlayerPrefs unlock flow; verify before renaming) |
| `6835` | `新的` | `siteui$$saa` | Protocol/prefix token passed to String.op_Equality & String.Replace in siteui.saa |
| `6839` | `时` | `System.Globalization.DateTimeFormatInfo$$CreateTokenHashTable`, `System.Globalization.DateTimeFormatInfoScanner$$get_KnownWords`, `zons$$Start` | SHARED_WITH_DOTNET: used by DateTimeFormatInfo/DateTimeFormatInfoScanner AND zons.Start |
| `6861` | `杀敌显示` | `kisuic$$Start`, `sfai$$Update` | Scene object name passed to GameObject.Find in sfai.Update & kisuic.Start |
| `6864` | `模式` | `TD$$Start`, `fenst$$Start`, `moskket$$Start` | Scene object name passed to GameObject.Find in TD.Start, moskket.Start, fenst.Start |
| `6869` | `武器数据` | `chou$$Start`, `uis$$Start` | Scene object name passed to GameObject.Find in uis.Start & chou.Start |
| `6871` | `游戏控制器` | `GRais$$Start` | Scene object name passed to GameObject.Find in GRais.Start |
| `6874` | `火麒麟-秘银` | `dengji$$tis` | Conservative UNSAFE: bare weapon name in dengji.tis (paired with dengji.set / PlayerPrefs unlock flow; verify before renaming) |
| `6876` | `玩家` | `architem$$OnTriggerEnter`, `bome$$CanSeePlayer1`, `fire$$kus` (+3) | Tag/entity literal '玩家' used across architem, sfai, fire, bome, hlh |
| `6881` | `秒` | `System.Globalization.DateTimeFormatInfo$$CreateTokenHashTable`, `System.Globalization.DateTimeFormatInfoScanner$$get_KnownWords`, `fenst$$Update` (+1) | SHARED_WITH_DOTNET: used by DateTimeFormatInfo/DateTimeFormatInfoScanner AND fenst |
| `6885` | `终极猎手ss` | `mos$$Start` | Scene object name passed to GameObject.Find in mos.Start |
| `6912` | `钢铁终结者ss` | `mos$$Start` | Scene object name passed to GameObject.Find in mos.Start |
| `6913` | `门` | `hp$$OnTriggerEnter` | Name/tag comparison passed to String.op_Equality in hp.OnTriggerEnter |

## 4. Complete Table of All 221 CJK String Literals

| Idx | Offset | Len | Original | Class | English | Methods | Notes |
|---:|---:|---:|---|---:|---|---|---|
| `426` | `12416` | `2232` | `$%+,0:<?A[^_'{\|}~¢«¬­®·¸»¼¿… (786 chars)` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `570` | `19744` | `8` | `(永久)` | `SAFE` | `(Permanent)` | `logins$$fus, uis$$tsii` | Shop/login UI suffix concate… (58 chars) |
| `618` | `20263` | `1586` | `-.09AZ__az··ÀÖØöøıĴľŁňŊžƀǃǍǰ… (574 chars)` | `UNSAFE` | — | `System.Xml.XmlCharType$$InitInstance` | .NET System.Xml character cl… (52 chars) |
| `620` | `21853` | `1586` | `-/0;A[_'a{·¸À×Ø÷øĲĴĿŁŉŊſƀǄǍǱ… (574 chars)` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `709` | `24726` | `112` | `0:٠٪۰ۺ०॰০ৰ੦ੰ૦૰୦୰௧௰౦౰೦೰൦൰๐๚໐໚༠༪၀၊፩፲០៪᠐᠚０：` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `785` | `26038` | `13` | `1秒后复活` | `SAFE` | `Respawn in 1s` | `tzhp.<fuse>d__16$$MoveNext` | Respawn countdown label in t… (52 chars) |
| `806` | `26290` | `13` | `2秒后复活` | `SAFE` | `Respawn in 2s` | `tzhp.<fuse>d__16$$MoveNext` | Respawn countdown label in t… (52 chars) |
| `813` | `26329` | `13` | `3秒后复活` | `SAFE` | `Respawn in 3s` | `tzhp.<fuse>d__16$$MoveNext` | Respawn countdown label in t… (52 chars) |
| `818` | `26384` | `13` | `4秒后复活` | `SAFE` | `Respawn in 4s` | `tzhp.<fuse>d__16$$MoveNext` | Respawn countdown label in t… (52 chars) |
| `825` | `26411` | `13` | `5秒后复活` | `SAFE` | `Respawn in 5s` | `tzhp.<fuse>d__16$$MoveNext` | Respawn countdown label in t… (52 chars) |
| `853` | `26659` | `1128` | `:;A[_'a{À×Ø÷øĲĴĿŁŉŊſƀǄǍǱǴǶǺȘ… (412 chars)` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `950` | `29114` | `23` | `======开始触摸=====` | `SAFE_DEBUG` | `=====Touch Start=====` | `CameraRotate$$Update` | Debug.Log in CameraRotate.Update |
| `951` | `29137` | `23` | `======释放触摸=====` | `SAFE_DEBUG` | `=====Touch End=====` | `CameraRotate$$Update` | Debug.Log in CameraRotate.Update |
| `995` | `31935` | `12` | `AA-12-秘银` | `UNSAFE` | — | `dengji$$tis` | Conservative UNSAFE: bare we… (126 chars) |
| `1005` | `32063` | `1126` | `AZ__azÀÖØöøıĴľŁňŊžƀǃǍǰǴǵǺȗɐʨ… (410 chars)` | `UNSAFE` | — | `System.Xml.XmlCharType$$InitInstance` | .NET System.Xml character cl… (52 chars) |
| `1006` | `33189` | `1124` | `AZazÀÖØöøıĴľŁňŊžƀǃǍǰǴǵǺȗɐʨʻˁ… (408 chars)` | `UNSAFE` | — | `System.Xml.XmlCharType$$InitInstance` | .NET System.Xml character cl… (52 chars) |
| `1492` | `51486` | `14` | `Cop 357-秘银` | `UNSAFE` | — | `dengji$$tis` | Conservative UNSAFE: bare we… (126 chars) |
| `1676` | `57898` | `23` | `E:\素材\模型导出\` | `UNSAFE` | — | `tu2d$$get_pathOutput` | Filesystem path passed to Di… (93 chars) |
| `1698` | `58131` | `16` | `EVO III - 秘银` | `UNSAFE` | — | `dengji$$tis` | Conservative UNSAFE: bare we… (126 chars) |
| `1959` | `67534` | `8` | `GZ不足` | `SAFE` | `Insufficient GZ` | `chou$$kes, chou$$kes2 (+1)` | Toast via uis.ts in chou.kes/kes2/kes3 |
| `1960` | `67542` | `11` | `GZ科技：` | `SAFE` | `GZ Tech: ` | `liao$$mmq` | Chat prefix via String.Concat in liao.mmq |
| `2527` | `84935` | `10` | `KAC-秘银` | `UNSAFE` | — | `dengji$$tis` | Conservative UNSAFE: bare we… (126 chars) |
| `2610` | `86629` | `12` | `M1216-秘银` | `UNSAFE` | — | `dengji$$tis` | Conservative UNSAFE: bare we… (126 chars) |
| `3490` | `112666` | `16` | `S后大门开启` | `SAFE` | `s until gate opens` | `pensd.<akil>d__8$$MoveNext` | Countdown suffix via String.… (63 chars) |
| `4589` | `164555` | `26` | `ai全部感染追击主角` | `SAFE_DEBUG` | `All AI infected, chasing player` | `fai$$Update` | AI debug status string in fai.Update |
| `4713` | `165780` | `19` | `bl阵营只攻击ai` | `SAFE_DEBUG` | `BL team attacks AI only` | `GRai$$Update` | Debug.Log in GRai.Update |
| `6255` | `184011` | `23` | `tempCell不能为空！` | `SAFE_DEBUG` | `tempCell cannot be null!` | `ScrollGridHorizontal$$Init, … (52 chars)` | Debug.LogError in ScrollGrid… (52 chars) |
| `6698` | `189179` | `6` | `Ⴀᄀ` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6699` | `189185` | `6` | `ᄀሀ` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6727` | `189350` | `21` | `␀ ﾻ꿿￿蟿￾߿` | `UNSAFE` | — | `System.Xml.XmlCharType$$IsPubidChar` | .NET System.Xml character cl… (52 chars) |
| `6743` | `189461` | `6` | `⺀⼀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6745` | `189473` | `6` | `⿰　` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6746` | `189479` | `6` | `　぀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6747` | `189485` | `6` | `぀゠` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6748` | `189491` | `6` | `゠㄀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6749` | `189497` | `6` | `㄀㄰` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6750` | `189503` | `6` | `㄰㆐` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6751` | `189509` | `6` | `㆐ㆠ` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6752` | `189515` | `6` | `ㆠ㇀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6753` | `189521` | `6` | `ㇰ㈀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6754` | `189527` | `6` | `㈀㌀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6755` | `189533` | `6` | `㌀㐀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6756` | `189539` | `6` | `㐀䷀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6757` | `189545` | `6` | `䷀一` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6758` | `189551` | `6` | `一ꀀ` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6759` | `189557` | `9` | `不可用` | `SAFE` | `Unavailable` | `jueit$$hzuang` | Toast via uis.ts in jueit.hzuang |
| `6760` | `189566` | `15` | `不能在少啦` | `SAFE` | `Cannot go lower` | `TDs$$sup, TDs$$sups (+2)` | Toast via uis.ts in TDs.sup/… (53 chars) |
| `6761` | `189581` | `12` | `中華民國` | `UNSAFE` | — | `System.Globalization.Calenda… (53 chars)` | .NET System.Globalization lo… (66 chars) |
| `6762` | `189593` | `15` | `中華民國曆` | `UNSAFE` | — | `System.Globalization.CalendarData$$.ctor` | .NET System.Globalization lo… (66 chars) |
| `6763` | `189608` | `6` | `主角` | `UNSAFE` | — | `killt$$kiddd` | Internal entity/role identif… (66 chars) |
| `6764` | `189614` | `26` | `主角变异开始追击ai` | `SAFE_DEBUG` | `Player mutated, chasing AI` | `fai$$Update` | AI debug status string in fai.Update |
| `6765` | `189640` | `49` | `主角距离大于其他ai距离，追击其他ai` | `SAFE_DEBUG` | `Player farther than AI, chasing AI` | `fai$$Update` | AI debug status string in fai.Update |
| `6766` | `189689` | `50` | `主角距离小于其他ai距离开始追击主角` | `SAFE_DEBUG` | `Player closer than AI, chasing player` | `fai$$Update` | AI debug status string in fai.Update |
| `6767` | `189739` | `19` | `人数达到上限!` | `SAFE` | `Max players reached!` | `TDs$$sup, TDs$$sups (+2)` | Toast via uis.ts in TDs.sup/… (53 chars) |
| `6768` | `189758` | `12` | `人类胜利` | `SAFE` | `Humans Win` | `jishiq$$jie` | Result display/print in jishiq.jie |
| `6769` | `189770` | `12` | `任务失败` | `SAFE` | `Mission Failed` | `ZJ$$Update, fet$$Update` | Result UI text in ZJ.Update & fet.Update |
| `6770` | `189782` | `12` | `任务胜利` | `SAFE` | `Mission Victory` | `fet$$Update` | Result UI text in fet.Update |
| `6771` | `189794` | `13` | `传送终点1` | `UNSAFE` | — | `tlss$$Start` | Scene object name passed to … (57 chars) |
| `6772` | `189807` | `14` | `保卫者AI：` | `SAFE` | `GR AI: ` | `TDs$$Update` | Counter label via String.Concat in TDs.Update |
| `6773` | `189821` | `27` | `修改成功，下关生效` | `SAFE` | `Saved; takes effect next round` | `TZ$$gsg` | Notice text in TZ.gsg |
| `6774` | `189848` | `3` | `倍` | `SAFE` | `x` | `xius$$StJump, xius$$StSpeed (+1)` | Multiplier suffix via String… (67 chars) |
| `6775` | `189851` | `3` | `关` | `SAFE` | `` | `xius$$stTz` | Stage suffix via String.Conc… (58 chars) |
| `6776` | `189854` | `6` | `关闭` | `SAFE` | `Off` | `xius$$StJump, xius$$StSpeed (+5)` | Toggle label in xius.StSpeed… (66 chars) |
| `6777` | `189860` | `12` | `出生点位` | `UNSAFE` | — | `TD$$Start` | Scene object name passed to … (55 chars) |
| `6778` | `189872` | `6` | `出错` | `SAFE` | `Error` | `MIS.<SendGetc>d__42$$MoveNext` | Toast via uis.ts in MIS.<SendGetc>d__42.MoveNext |
| `6779` | `189878` | `3` | `分` | `UNSAFE` | — | `System.Globalization.DateTim… (130 chars)` | SHARED_WITH_DOTNET: used by … (85 chars) |
| `6780` | `189881` | `9` | `分数：` | `SAFE` | `Score: ` | `TZ$$sheng` | Score label via String.Concat in TZ.sheng |
| `6781` | `189890` | `18` | `列表有问题！` | `SAFE_DEBUG` | `List error!` | `UIHorizontal$$Refresh` | Debug.LogError in UIHorizontal.Refresh |
| `6782` | `189908` | `18` | `到达目标地点` | `SAFE_DEBUG` | `Reached destination` | `sbot$$xuns, sfai$$xuns` | AI debug status string in sbot.xuns & sfai.xuns |
| `6783` | `189926` | `6` | `发现` | `SAFE_DEBUG` | `Found ` | `GRai$$sb2, GRai$$sbl` | Debug.Log prefix in GRai.sbl & GRai.sb2 |
| `6784` | `189932` | `8` | `发现ai` | `SAFE_DEBUG` | `Found AI` | `GRai$$Update` | Debug.Log in GRai.Update |
| `6785` | `189940` | `12` | `发现敌人` | `SAFE_DEBUG` | `Enemy spotted` | `knidot$$CanSeePlayer1` | Debug.Log in knidot.CanSeePlayer1 |
| `6786` | `189952` | `15` | `发现新版本` | `SAFE` | `New version available` | `logins.<SendGet>d__39$$MoveNext` | Update dialog text in logins… (52 chars) |
| `6787` | `189967` | `24` | `嗨，哥们，你挂了` | `SAFE` | `Hey buddy, you died` | `NPC_Attacked$$numAdjust` | Death message string in NPC_Attacked.numAdjust |
| `6788` | `189991` | `13` | `图片导出-` | `UNSAFE` | — | `tu2d$$ExportTxt2Ds` | Export filename prefix in tu2d.ExportTxt2Ds |
| `6789` | `190004` | `6` | `圆形` | `SAFE` | `Circle` | `seu$$Start, seu$$setzx` | Crosshair shape UI label in seu.Start/setzx |
| `6790` | `190010` | `6` | `坚守` | `SAFE` | `Hold ` | `pensd.<aki2>d__9$$MoveNext` | Countdown prefix via String.… (63 chars) |
| `6791` | `190016` | `3` | `大` | `UNSAFE` | — | `System.Globalization.Japanes… (49 chars)` | .NET System.Globalization lo… (66 chars) |
| `6792` | `190019` | `6` | `大正` | `UNSAFE` | — | `System.Globalization.Japanes… (49 chars)` | .NET System.Globalization lo… (66 chars) |
| `6793` | `190025` | `11` | `奖励GZ：` | `SAFE` | `GZ Reward: ` | `jie$$Start` | Reward label via String.Concat in jie.Start |
| `6794` | `190036` | `12` | `奖励GZ：0` | `SAFE` | `GZ Reward: 0` | `jie$$Start` | Zero-reward fallback UI text in jie.Start |
| `6795` | `190048` | `21` | `奖励：AA-12-秘银` | `SAFE` | `Reward: AA-12-Mithril` | `dengji$$tis` | Level-up reward UI display in dengji.tis |
| `6796` | `190069` | `23` | `奖励：Cop 357-秘银` | `SAFE` | `Reward: Cop 357-Mithril` | `dengji$$tis` | Level-up reward UI display in dengji.tis |
| `6797` | `190092` | `23` | `奖励：EVO III-秘银` | `SAFE` | `Reward: EVO III-Mithril` | `dengji$$tis` | Level-up reward UI display in dengji.tis |
| `6798` | `190115` | `19` | `奖励：KAC-秘银` | `SAFE` | `Reward: KAC-Mithril` | `dengji$$tis` | Level-up reward UI display in dengji.tis |
| `6799` | `190134` | `21` | `奖励：M1216-秘银` | `SAFE` | `Reward: M1216-Mithril` | `dengji$$tis` | Level-up reward UI display in dengji.tis |
| `6800` | `190155` | `25` | `奖励：斯泰尔-秘银` | `SAFE` | `Reward: Steyr-Mithril` | `dengji$$tis` | Level-up reward UI display in dengji.tis |
| `6801` | `190180` | `12` | `奖励：无` | `SAFE` | `Reward: None` | `dengji$$tis` | Level-up reward UI display in dengji.tis |
| `6802` | `190192` | `25` | `奖励：火麒麟-秘银` | `SAFE` | `Reward: Fire Qilin-Mithril` | `dengji$$tis` | Level-up reward UI display in dengji.tis |
| `6803` | `190217` | `9` | `寻路中` | `SAFE_DEBUG` | `Pathfinding` | `sbot$$xuns, sfai$$xuns` | AI debug status string in sbot.xuns & sfai.xuns |
| `6804` | `190226` | `9` | `已关闭` | `SAFE` | `Disabled` | `seu$$Start, seu$$setrg` | Setting state label in seu.Start/setrg |
| `6805` | `190235` | `9` | `已开启` | `SAFE` | `Enabled` | `seu$$Start, seu$$setrg` | Setting state label in seu.Start/setrg |
| `6806` | `190244` | `9` | `已拥有` | `SAFE` | `Already owned` | `DemoCell$$ButtonListener` | Toast via uis.ts in DemoCell.ButtonListener |
| `6807` | `190253` | `18` | `已是最新版本` | `SAFE` | `Already up to date` | `logins.<SendGet>d__39$$MoveNext` | Update check UI text in logi… (54 chars) |
| `6808` | `190271` | `9` | `已解锁` | `SAFE` | `Unlocked` | `items$$Update` | Item status label in items.Update |
| `6809` | `190280` | `3` | `平` | `UNSAFE` | — | `System.Globalization.Japanes… (49 chars)` | .NET System.Globalization lo… (66 chars) |
| `6810` | `190283` | `6` | `平成` | `UNSAFE` | — | `System.Globalization.Japanes… (49 chars)` | .NET System.Globalization lo… (66 chars) |
| `6811` | `190289` | `3` | `年` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6812` | `190292` | `12` | `幽灵猎手` | `UNSAFE` | — | `sfai.<Reload>d__63$$MoveNext… (57 chars)` | Runtime match token passed t… (87 chars) |
| `6813` | `190304` | `12` | `幽灵胜利` | `SAFE` | `Ghosts Win` | `jishiq$$jie` | Result display/print in jishiq.jie |
| `6814` | `190316` | `33` | `应该有叫'content'的子物体` | `SAFE_DEBUG` | `Expected child object named 'content'` | `MyLoopList<object, object>$$Init` | Debug.LogError in MyLoopList.Init |
| `6815` | `190349` | `6` | `开启` | `SAFE` | `On` | `xius$$stKd, xius$$stTdwd (+3)` | Toggle label in xius.stTdwd/… (51 chars) |
| `6816` | `190355` | `12` | `开始传送` | `SAFE` | `Teleporting...` | `bugce.<chuan>d__10$$MoveNext` | Safe-zone teleport notice in… (56 chars) |
| `6817` | `190367` | `12` | `开始接触` | `SAFE_DEBUG` | `Contact started` | `fires$$OnTriggerEnter` | Debug.Log in fires.OnTriggerEnter |
| `6818` | `190379` | `6` | `开门` | `SAFE` | `Door opened` | `hp$$OnTriggerEnter` | Trigger notice text in hp.OnTriggerEnter |
| `6819` | `190385` | `19` | `当前生命值 ：` | `SAFE` | `Current HP: ` | `NPC_Attacked$$numAdjust` | HP label via String.Concat i… (52 chars) |
| `6820` | `190404` | `6` | `思考` | `SAFE_DEBUG` | `Thinking` | `sbot.<s1>d__54$$MoveNext` | AI debug status string in sb… (49 chars) |
| `6821` | `190410` | `12` | `感染主角` | `SAFE_DEBUG` | `Infect player` | `sfai.<Reloadd>d__62$$MoveNext` | Debug.Log in sfai.<Reloadd>d__62.MoveNext |
| `6822` | `190422` | `16` | `感染主角ssss` | `SAFE_DEBUG` | `Infect player (ssss)` | `sfai.<Reloadd>d__62$$MoveNext` | Debug.Log in sfai.<Reloadd>d__62.MoveNext |
| `6823` | `190438` | `12` | `我在守点` | `SAFE_DEBUG` | `Holding point` | `cte$$sf` | AI debug status string in cte.sf |
| `6824` | `190450` | `15` | `我的分数：` | `SAFE` | `My Score: ` | `fens$$Start` | Score label via String.Concat in fens.Start |
| `6825` | `190465` | `9` | `扎针中` | `SAFE_DEBUG` | `Healing...` | `medical$$tutu` | Debug.Log in medical.tutu |
| `6826` | `190474` | `18` | `找到新目标！` | `SAFE_DEBUG` | `New target found!` | `AIBehaviour$$NewTargetAppearsWhileMoving` | Debug.Log in AIBehaviour.New… (52 chars) |
| `6827` | `190492` | `6` | `拉枪` | `UNSAFE` | — | `as1$$pcs, as1$$tutusss` | Coroutine name passed to Mon… (79 chars) |
| `6828` | `190498` | `12` | `提示模块` | `UNSAFE` | — | `jishiq.<kenss>d__14$$MoveNext` | Scene object name passed to … (75 chars) |
| `6829` | `190510` | `6` | `攻击` | `SAFE_DEBUG` | `Attack` | `killt$$kiddd` | Debug status string in killt.kiddd |
| `6830` | `190516` | `15` | `攻击力提升` | `SAFE` | `ATK UP ` | `mos$$tehpUP` | Buff text via String.Concat in mos.tehpUP |
| `6831` | `190531` | `12` | `数值有误` | `SAFE` | `Invalid value` | `TZ$$gsg` | Toast via jiance.tise in TZ.gsg |
| `6832` | `190543` | `7` | `斩杀k` | `SAFE_DEBUG` | `Execute k` | `Ghostbladek$$zhan` | Debug.Log in Ghostbladek.zhan |
| `6833` | `190550` | `12` | `斩杀触发` | `SAFE_DEBUG` | `Execute triggered` | `sfais$$upd` | Debug.Log in sfais.upd |
| `6834` | `190562` | `16` | `斯泰尔-秘银` | `UNSAFE` | — | `dengji$$tis` | Conservative UNSAFE: bare we… (126 chars) |
| `6835` | `190578` | `6` | `新的` | `UNSAFE` | — | `siteui$$saa` | Protocol/prefix token passed… (81 chars) |
| `6836` | `190584` | `37` | `无法获取手机特征码,请重试` | `SAFE` | `Failed to get device ID, retry` | `MIS$$getid` | Toast via uis.ts in MIS.getid |
| `6837` | `190621` | `15` | `无网络连接` | `SAFE` | `No network connection` | `logins$$Start` | Login status text in logins.Start |
| `6838` | `190636` | `3` | `日` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6839` | `190639` | `3` | `时` | `UNSAFE` | — | `System.Globalization.DateTim… (130 chars)` | SHARED_WITH_DOTNET: used by … (87 chars) |
| `6840` | `190642` | `3` | `明` | `UNSAFE` | — | `System.Globalization.Japanes… (49 chars)` | .NET System.Globalization lo… (66 chars) |
| `6841` | `190645` | `6` | `明治` | `UNSAFE` | — | `System.Globalization.Japanes… (49 chars)` | .NET System.Globalization lo… (66 chars) |
| `6842` | `190651` | `9` | `星期一` | `SAFE` | `Monday` | `zons$$Start` | DayOfWeek display mapping (c… (67 chars) |
| `6843` | `190660` | `9` | `星期三` | `SAFE` | `Wednesday` | `zons$$Start` | DayOfWeek display mapping in zons.Start |
| `6844` | `190669` | `9` | `星期二` | `SAFE` | `Tuesday` | `zons$$Start` | DayOfWeek display mapping in zons.Start |
| `6845` | `190678` | `9` | `星期五` | `SAFE` | `Friday` | `zons$$Start` | DayOfWeek display mapping in zons.Start |
| `6846` | `190687` | `9` | `星期六` | `SAFE` | `Saturday` | `zons$$Start` | DayOfWeek display mapping in zons.Start |
| `6847` | `190696` | `9` | `星期四` | `SAFE` | `Thursday` | `zons$$Start` | DayOfWeek display mapping in zons.Start |
| `6848` | `190705` | `9` | `星期日` | `SAFE` | `Sunday` | `zons$$Start` | DayOfWeek display mapping in zons.Start |
| `6849` | `190714` | `3` | `昭` | `UNSAFE` | — | `System.Globalization.Japanes… (49 chars)` | .NET System.Globalization lo… (66 chars) |
| `6850` | `190717` | `6` | `昭和` | `UNSAFE` | — | `System.Globalization.Japanes… (49 chars)` | .NET System.Globalization lo… (66 chars) |
| `6851` | `190723` | `18` | `昵称获取失败` | `SAFE` | `Failed to fetch nickname` | `site.<SendGets>d__17$$MoveNext` | Nickname fetch error UI in s… (56 chars) |
| `6852` | `190741` | `12` | `显示背包` | `SAFE_DEBUG` | `Show backpack` | `bbg$$bbgss1` | Debug.Log in bbg.bbgss1 |
| `6853` | `190753` | `3` | `時` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6854` | `190756` | `6` | `暂无` | `SAFE` | `None` | `fenst.<sw>d__21$$MoveNext` | Empty rank slot placeholder … (55 chars) |
| `6855` | `190762` | `3` | `月` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6856` | `190765` | `21` | `服务器连接失败` | `SAFE` | `Server connection failed` | `logins.<SendGet>d__39$$MoveNext` | Login error UI in logins.<SendGet>d__39.MoveNext |
| `6857` | `190786` | `50` | `服务器连接失败(服务器可能正在睡觉)` | `SAFE` | `Server connection failed (sleeping?)` | `logins.<SendGet>d__39$$MoveNext` | Login error UI in logins.<SendGet>d__39.MoveNext |
| `6858` | `190836` | `9` | `未发现` | `SAFE_DEBUG` | `Not spotted` | `knidot$$CanSeePlayer1` | Debug.Log in knidot.CanSeePlayer1 |
| `6859` | `190845` | `9` | `未死亡` | `SAFE_DEBUG` | `Alive` | `killt$$kiddd` | Debug status string in killt.kiddd |
| `6860` | `190854` | `9` | `未解锁` | `SAFE` | `Locked` | `items$$Update` | Item status label in items.Update |
| `6861` | `190863` | `12` | `杀敌显示` | `UNSAFE` | — | `kisuic$$Start, sfai$$Update` | Scene object name passed to … (73 chars) |
| `6862` | `190875` | `6` | `标准` | `SAFE` | `Standard` | `seu$$Start, seu$$setzx` | Crosshair shape UI label in seu.Start/setzx |
| `6863` | `190881` | `15` | `检测更新中` | `SAFE` | `Checking for updates...` | `logins$$Start` | Login status text in logins.Start |
| `6864` | `190896` | `6` | `模式` | `UNSAFE` | — | `TD$$Start, fenst$$Start (+1)` | Scene object name passed to … (83 chars) |
| `6865` | `190902` | `19` | `横纵不能为0！` | `SAFE_DEBUG` | `Width and height cannot be 0!` | `UIHorizontal$$InitData` | Debug.LogError in UIHorizontal.InitData |
| `6866` | `190921` | `25` | `正在传送安全区(1s)` | `SAFE` | `Teleporting to safe zone (1s)` | `bugce.<chuan>d__10$$MoveNext` | Countdown notice in bugce.<chuan>d__10.MoveNext |
| `6867` | `190946` | `25` | `正在传送安全区(2s)` | `SAFE` | `Teleporting to safe zone (2s)` | `bugce.<chuan>d__10$$MoveNext` | Countdown notice in bugce.<chuan>d__10.MoveNext |
| `6868` | `190971` | `25` | `正在传送安全区(3s)` | `SAFE` | `Teleporting to safe zone (3s)` | `bugce.<chuan>d__10$$MoveNext` | Countdown notice in bugce.<chuan>d__10.MoveNext |
| `6869` | `190996` | `12` | `武器数据` | `UNSAFE` | — | `chou$$Start, uis$$Start` | Scene object name passed to … (69 chars) |
| `6870` | `191008` | `6` | `永久` | `SAFE` | `Permanent` | `jueit$$Start` | Duration label in jueit.Start |
| `6871` | `191014` | `15` | `游戏控制器` | `UNSAFE` | — | `GRais$$Start` | Scene object name passed to … (58 chars) |
| `6872` | `191029` | `12` | `游戏结束` | `SAFE_DEBUG` | `Game Over` | `TD$$jies` | Debug.Log in TD.jies |
| `6873` | `191041` | `14` | `潜伏者AI：` | `SAFE` | `BL AI: ` | `TDs$$Update` | Counter label via String.Concat in TDs.Update |
| `6874` | `191055` | `16` | `火麒麟-秘银` | `UNSAFE` | — | `dengji$$tis` | Conservative UNSAFE: bare we… (126 chars) |
| `6875` | `191071` | `14` | `猎杀开始!!` | `SAFE` | `The Hunt Begins!!` | `ZJ.<daojishi>d__20$$MoveNext` | Bio/escape countdown end lab… (61 chars) |
| `6876` | `191085` | `6` | `玩家` | `UNSAFE` | — | `architem$$OnTriggerEnter, bo… (50 chars)` | Tag/entity literal '玩家' used… (67 chars) |
| `6877` | `191091` | `15` | `玩家加载中` | `SAFE` | `Loading players...` | `daojishi$$Update` | Match start status text in daojishi.Update |
| `6878` | `191106` | `33` | `玩家加载完成，游戏开始` | `SAFE` | `Players ready, game starting!` | `daojishi$$Update` | Match start status text in daojishi.Update |
| `6879` | `191139` | `12` | `禁言成功` | `SAFE` | `Muted successfully` | `siteui.<jins>d__40$$MoveNext` | Toast via uis.ts in siteui.<jins>d__40.MoveNext |
| `6880` | `191151` | `12` | `离线模式` | `SAFE` | `Offline Mode` | `logins$$extts` | Login status text in logins.extts |
| `6881` | `191163` | `3` | `秒` | `UNSAFE` | — | `System.Globalization.DateTim… (130 chars)` | SHARED_WITH_DOTNET: used by … (82 chars) |
| `6882` | `191166` | `27` | `移动时未找到新目标` | `SAFE_DEBUG` | `No new target while moving` | `AIBehaviour$$NewTargetAppearsWhileMoving` | Debug.Log in AIBehaviour.New… (52 chars) |
| `6883` | `191193` | `3` | `第` | `SAFE` | `Stage ` | `xius$$stTz` | Stage prefix via String.Concat in xius.stTz |
| `6884` | `191196` | `12` | `等级不足` | `SAFE` | `Level too low` | `items$$zhuang` | Toast via tans.tan in items.zhuang |
| `6885` | `191208` | `14` | `终极猎手ss` | `UNSAFE` | — | `mos$$Start` | Scene object name passed to … (56 chars) |
| `6886` | `191222` | `12` | `网络错误` | `SAFE` | `Network error` | `MIS.<ps>d__45$$MoveNext, MIS… (49 chars)` | Toast via uis.ts in MIS.<ps>/<psc>.MoveNext |
| `6887` | `191234` | `9` | `胜利!!!` | `SAFE` | `Victory!!!` | `ZJ$$shengs` | Victory UI text in ZJ.shengs |
| `6888` | `191243` | `15` | `获得经验：` | `SAFE` | `EXP Gained: ` | `fens$$Start` | EXP label via String.Concat in fens.Start |
| `6889` | `191258` | `12` | `装备成功` | `SAFE` | `Equipped!` | `items$$zhuang` | Toast via tans.tan in items.zhuang |
| `6890` | `191270` | `9` | `观战中` | `SAFE_DEBUG` | `Spectating` | `yhps.<mnnhd>d__29$$MoveNext` | Debug.Log in yhps.<mnnhd>d__29.MoveNext |
| `6891` | `191279` | `10` | `触摸中~` | `SAFE_DEBUG` | `Touching~` | `hzuan$$OnGUI, test$$OnGUI` | MonoBehaviour.print in test.OnGUI & hzuan.OnGUI |
| `6892` | `191289` | `42` | `误入bug区系统已自动拉回出生地` | `SAFE` | `Entered bug zone, returning to spawn` | `sove$$OnTriggerEnter` | Anti-bug trigger notice in sove.OnTriggerEnter |
| `6893` | `191331` | `18` | `请勿重复提交` | `SAFE` | `Do not submit repeatedly` | `fenst$$hus` | Notice text in fenst.hus |
| `6894` | `191349` | `15` | `请求提交中` | `SAFE` | `Submitting request...` | `MIS$$getid` | Status notice in MIS.getid |
| `6895` | `191364` | `21` | `请联网更新版本` | `SAFE` | `Connect online to update` | `logins$$Start` | Login notice text in logins.Start |
| `6896` | `191385` | `6` | `转化` | `SAFE_DEBUG` | `Transform` | `medical$$zz` | Debug.Log in medical.zz |
| `6897` | `191391` | `12` | `转生成功` | `SAFE_DEBUG` | `Rebirth succeeded` | `mos$$zhuansheng` | Debug.Log in mos.zhuansheng |
| `6898` | `191403` | `9` | `输出：` | `SAFE` | `Output: ` | `MIS.<SendGetc>d__42$$MoveNext` | Result prefix via String.Con… (63 chars) |
| `6899` | `191412` | `9` | `还有：` | `SAFE` | `Remaining: ` | `zons$$Start` | Countdown prefix in zons.Start |
| `6900` | `191421` | `75` | `这是一堆文字，具体多少我也不知道，反正就是一堆文字` | `SAFE` | `Placeholder sample text.` | `texts$$Start` | Demo text component placeholder in texts.Start |
| `6901` | `191496` | `21` | `逃跑时间!（10）` | `SAFE` | `Escape time! (10)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6902` | `191517` | `20` | `逃跑时间!（1）` | `SAFE` | `Escape time! (1)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6903` | `191537` | `20` | `逃跑时间!（2）` | `SAFE` | `Escape time! (2)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6904` | `191557` | `20` | `逃跑时间!（3）` | `SAFE` | `Escape time! (3)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6905` | `191577` | `20` | `逃跑时间!（4）` | `SAFE` | `Escape time! (4)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6906` | `191597` | `20` | `逃跑时间!（5）` | `SAFE` | `Escape time! (5)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6907` | `191617` | `20` | `逃跑时间!（6）` | `SAFE` | `Escape time! (6)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6908` | `191637` | `20` | `逃跑时间!（7）` | `SAFE` | `Escape time! (7)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6909` | `191657` | `20` | `逃跑时间!（8）` | `SAFE` | `Escape time! (8)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6910` | `191677` | `20` | `逃跑时间!（9）` | `SAFE` | `Escape time! (9)` | `ZJ.<daojishi>d__20$$MoveNext` | Countdown label in ZJ.<daojishi>d__20.MoveNext |
| `6911` | `191697` | `12` | `重新寻路` | `SAFE_DEBUG` | `Re-pathfinding` | `sbot.<s1>d__54$$MoveNext` | AI debug status string in sb… (49 chars) |
| `6912` | `191709` | `17` | `钢铁终结者ss` | `UNSAFE` | — | `mos$$Start` | Scene object name passed to … (56 chars) |
| `6913` | `191726` | `3` | `门` | `UNSAFE` | — | `hp$$OnTriggerEnter` | Name/tag comparison passed t… (69 chars) |
| `6914` | `191729` | `15` | `阵亡次数：` | `SAFE` | `Deaths: ` | `TZ$$sheng` | Deaths label via String.Concat in TZ.sheng |
| `6915` | `191744` | `12` | `限制购买` | `SAFE` | `Purchase restricted` | `DemoCell$$ButtonListener` | Toast via uis.ts in DemoCell.ButtonListener |
| `6916` | `191756` | `6` | `隐藏` | `SAFE` | `Hidden` | `jueit$$Start` | Character visibility/status label in jueit.Start |
| `6917` | `191762` | `47` | `需要添加一个<LineRenderer>组件！！！` | `SAFE_DEBUG` | `Requires a <LineRenderer> component!!!` | `trail_test$$Start` | Warning string in trail_test.Start |
| `6918` | `191809` | `9` | `非卖品` | `SAFE` | `Not for sale` | `DemoCell$$setDate, itemli$$shuaui` | Shop price label in DemoCell… (52 chars) |
| `6919` | `191818` | `33` | `首次进入需要先连接网络` | `SAFE` | `First launch requires network` | `logins$$Start` | Login notice text in logins.Start |
| `6922` | `191863` | `6` | `가ힰ` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6923` | `191869` | `3` | `년` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6924` | `191872` | `6` | `단기` | `UNSAFE` | — | `System.Globalization.Calenda… (53 chars)` | .NET System.Globalization lo… (66 chars) |
| `6925` | `191878` | `3` | `분` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6926` | `191881` | `3` | `시` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6927` | `191884` | `3` | `월` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6928` | `191887` | `3` | `일` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6929` | `191890` | `3` | `초` | `UNSAFE` | — | `System.Globalization.DateTim… (125 chars)` | .NET System.Globalization lo… (66 chars) |
| `6965` | `192036` | `6` | `豈` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6967` | `192045` | `6` | `豈ﬀ` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6971` | `192069` | `6` | `︠︰` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6972` | `192075` | `6` | `︰﹐` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6974` | `192087` | `6` | `ﹰ＀` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6975` | `192093` | `6` | `＀￰` | `UNSAFE` | — | `System.Text.RegularExpressio… (53 chars)` | .NET RegexCharClass Unicode … (57 chars) |
| `6976` | `192099` | `3` | `：` | `SAFE` | `: ` | `siteui$$at` | Fullwidth colon separator vi… (56 chars) |

## 5. `assets/bin/Data/data.unity3d` Read-Only Inspection

- **Format:** `UnityFS` format v7, Unity revision `2020.3.12f1c1`, size `958,070,689` bytes (913.69 MiB)
- **Blocks Info:** `LZ4HC` (`comp=67,683`, `uncomp=182,730`), `flags=0x43` (`at_end=False`, `combined=True`)
- **Blocks:** `17,388` total (`17,337` LZ4, `51` uncompressed); uncompressed total `2,279,012,015` bytes (~2.12 GiB)
- **Directory entries:** `216` (scenes `level0`–`level50`, `sharedassets0`–`sharedassets50`, `globalgamemanagers`, `resources.assets`, GI lightmaps, `.resS` streams)
- **Python asset tooling status:** `UnityPy`, `lz4`, `lz4.block` are **NOT installed** in this environment.

### Where Baked Chinese UI Text & Labels Live in `data.unity3d`

Using a pure-Python LZ4 block scanner (read-only), **7,145** length-prefixed UTF-8 CJK string hits were extracted across the 15 scanned non-streamed entries (saved in `unity3d_strings_*.txt`):

| Bundle Entry | Hits | Examples / Category |
|---|---:|---|
| `globalgamemanagers` | 29 | App title (`GZ穿越火线`) and **scene build paths** (`Assets/Scenes/pref/extmap/寂静村/map3.unity` etc.) — **DO NOT rename scene paths** |
| `level0` | 233 | Main lobby / UI buttons, modes, maps, characters (`开始游戏`, `团队竞技`, `个人竞技`, `主武器`, `副武器`, `近战武器`, `投掷武器`, `我的GP`, `昵称`, `更新`, `关闭`, `取消`, `永久`) |
| `level1` | 9 | Loading screen labels & map names (`加载中`, `正在载入`, `终结者模式`, `生化酒店`, `寂静村`) |
| `level2` | 4 | Post-match / HUD labels (`游戏结束`, `继 续`, `0分`, `领舞`) |
| `level3`–`level5`, `level8`–`level11`, `level19` | 837–869 each | **Baked weapon/item display names** duplicated per scene (e.g. `黄金沙漠之鹰`, `火麒麟`, `巴雷特雷神`, `AWM-天龙`, `马来剑-毁灭`, `海星手雷`) |
| `sharedassets0.assets`, `sharedassets4.assets`, `sharedassets19.assets` | 6–9 each | Material names (`新建材质`), audio clip names (`bgm_track3_loop仓库`), prefab/status names (`正确`, `飞虎队BL`) |

### Asset-Patching Conclusion

- `global-metadata.dat` patching covers **only** C# code string literals (104 `SAFE` UI strings, e.g., respawn countdowns, result banners, shop/level-up toasts, settings toggles, DayOfWeek labels).
- **All main-menu button labels, map/mode pickers, weapon names, and lobby UI text** live inside `data.unity3d` (`level0`–`level50`, `sharedassets*`, and unscanned `resources.assets` / `level6`–`level7` / `level12`–`level50` — skipped during fast scan due to size/missing `UnityPy`+`lz4`).
- Patching those requires a **separate Unity asset pipeline** (`pip install UnityPy lz4`) editing only `UnityEngine.UI.Text.m_Text` / localized display fields — **never** renaming `GameObject.m_Name`, scene paths, material/audio asset names, or `AnimationClip`/`Animator` state names!
- **Practical note on fonts:** ASCII English characters are universally present in the existing Unity/OS fonts, so English UI strings will render cleanly without adding font atlases (though longer English strings may clip or wrap in narrow fixed-width UI Text boxes — worth testing on-device).

## 6. Usage

```powershell
# Dry run (default SAFE UI subset only)
python patch_metadata_i18n.py --dry-run

# Write patched copy to a new file (never overwrites original) + auto-verify
python patch_metadata_i18n.py --out test_out\global-metadata.dat

# Standalone verification of any patched metadata copy
python patch_metadata_i18n.py --verify test_out\global-metadata.dat

# Optional: also translate SAFE_DEBUG log strings
python patch_metadata_i18n.py --include-debug --out test_out\global-metadata.with-debug.dat
```
