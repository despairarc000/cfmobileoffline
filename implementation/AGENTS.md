# Provisional native lifetime/round source only

Generate/replay authored prototype in host memory. No APK, live native hooking, arming, game writes or policy input. Preserve old Phase2/3 and original vendor inputs. Never export raw GameObject/component handles or vendor bytes. A birth receipt is not LIVE_READY; death and Destroy-request return do not acknowledge destruction or action neutralization. Actual Start/scene/time/live component and target generation evidence, serialized callbacks and quiescent inspection must be verified separately before any live integration.
