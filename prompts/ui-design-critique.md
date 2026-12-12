# UI and UX design critique prompts

For anyone asking an assistant to review an interface, screenshot or flow. Attach the image or paste the spec.

## 1. Structured critique
```
Critique this interface. Context: [who uses it, on what device, doing what]. For each finding give: where it is, what happens to the person, severity (blocks the task, slows the task, polish), and one concrete fix. Rank by severity. Start with what works, in two lines, so I know what to keep.
```

## 2. First-five-seconds test
```
Look at this screen as someone seeing it for the first time. Say what you think it is for, what you would do first, and what you were unsure about. Then compare that to this intent: [intent]. List the gaps.
```

## 3. States and edge cases
```
List every state this screen or flow needs and mark which ones are shown: empty, loading, partial, error, offline, permission denied, long text, many items, first run, success. For each missing state, say what the person would see today and what they should see.
```

## 4. Accessibility pass
```
Review this design for: color contrast of text and controls, target sizes, focus order, labels for icon-only controls, reliance on color alone, motion, and text that cannot scale. Give each issue a location and a fix. Say what you could not judge from a static image.
```

## 5. Copy review
```
Rewrite the interface text below so each label says what will happen, each error says what went wrong and what to do, and each empty state says why it is empty and the next step. Keep the length similar. List the original and the rewrite side by side.

TEXT:
[paste]
```

## 6. Design system consistency
```
Here are my tokens: [paste]. Here is the screen: [attach]. List every place the screen uses a color, size, radius or font that is not in the tokens, and suggest the nearest token.
```
