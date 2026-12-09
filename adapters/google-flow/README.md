# Google Flow adapter

This adapter records what v0.1 knows about Google Flow.

`capabilities.json` is the capability manifest. Native duration, frame rate, shot count, and audio support are `unknown`. The status is `capability_unverified`. A 15-second plan is an editorial target. It is not a claim that Google Flow accepts 15 seconds, 24 fps, or a fixed shot count natively.

When native duration is unknown, the renderer does not invent a multi-clip split and does not change the requested total. A multi-clip proposal is produced only by the plan helper when a caller supplies a known shorter native duration. That helper is not wired to a guessed Google Flow limit.

No model API is called.
