# Frontend agent notes

## ui-sdk

Before using ui-sdk, follow the `ui-sdk` skill if it's installed, and read `node_modules/@ui-sdk/react/docs/llms.txt`.

To build a new component, also search `node_modules/@ui-sdk/react/docs/core.md` by heading, and read `rendering.md` next to it.

Don't import `@ui-sdk/core/web.css`: it targets bare `a` elements and `data-slot` names our shadcn components also use, and breaks their styles. Style ui-sdk parts with Tailwind and the tokens in `src/styles.css`.
