# Configuration

Both deployed viewers use the same six-feed geometry and output mode. The [sanitized deployment snapshot](../examples/six-feed-wall.example.yaml) preserves the verified layout, viewport order, spacing and 1080p60 mode. The feed names and addresses in the snapshot are fictional. Use your private configuration for live playback.

Use [the synthetic sample](../examples/wall.example.yaml) as a schema example. For a single-feed pilot retain Alpha and its viewport only. Replace the URL in your external copy. Every feed must be referenced, and the names are case-sensitive. Use viewer-only credentials and protect the entire URL, including the path. Never source a legacy shell configuration.

A list of four viewports fills a two-by-two grid in order. Omit the mode to start with the negotiated display mode. Use an advertised mode only after testing. For a wall with one larger source, the following fragment shows how repeated letters form square spans and dots reserve background. Pair it with the same four fictional feed names.

~~~yaml
displays:
  - layout: |
      a a b
      a a c
      d . .
    viewports:
      - slot: a
        feeds: [Alpha]
      - slot: b
        feeds: [Bravo]
      - slot: c
        feeds: [Charlie]
      - slot: d
        feeds: [Delta]
~~~

The [layout parser](https://github.com/snoack/viewpie/blob/v0.1.1/src/layout.rs) requires equal row and column counts and filled square blocks. A legacy rectangle with inclusive endpoints has width equal to right minus left plus one. Confirm the actual panel scaling with a test grid. Tile size alone does not reduce source decode cost.

For H.264 on Pi 3B+, start with substreams and add sources gradually. Avoid assuming that HEVC or a different board generation shares the same acceleration path. Check actual negotiated codecs and frame rate before attributing dropped frames to networking.
