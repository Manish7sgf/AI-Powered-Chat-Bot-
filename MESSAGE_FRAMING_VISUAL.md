# Message Framing Visual Reference

## Current Desktop Layout (68% max-width)

```
┌─────────────────────────────────────────────────────────┐
│ Chat Messages Container (100% width)                     │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  🤖 ┌─────────────────────────────────────┐             │
│     │ Hello! I'm IndiAI. How can I help?   │             │
│     └─────────────────────────────────────┘             │
│     11:23 AM  [Copy] [Speak] [👍] [👎]                  │
│                                                           │
│ (1.5rem gap)                                             │
│                                                           │
│                      ┌────────────────────────────────┐  │
│                      │ I need help with Python code.  │  │
│                      └────────────────────────────────┘  │
│                      11:24 AM                            │
│ 👤                                                       │
│                                                           │
│ (1.5rem gap)                                             │
│                                                           │
│  🤖 ┌─────────────────────────────────────┐             │
│     │ Sure! I'd be happy to assist...      │             │
│     └─────────────────────────────────────┘             │
│     11:25 AM  [Copy] [Speak] [👍] [👎]                  │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

## Message Structure Breakdown

### Bot Message (Left-aligned)
```
┌─────────────────────┐
│ 🤖 [0.75rem] [Bubble & Meta]
│ 40px               max 68%
│ top-align to text
└─────────────────────┘
```

**CSS Classes:**
- `.message-wrapper.bot-msg` → `justify-content: flex-start`
- `.message.bot` → `flex-direction: row (default)`
- `.message-avatar` → 40px, flex-shrink: 0, margin-top: 0.25rem
- `.message-content` → flex column, gap: 0.5rem
- `.message-bubble` → padding: 0.875rem 1.125rem

### User Message (Right-aligned)
```
                    ┌─────────────────────┐
                    │ [Bubble & Meta] [0.75rem] 👤
                    │                   max 68%    40px
                    │                           top-align
                    └─────────────────────┘
```

**CSS Classes:**
- `.message-wrapper.user-msg` → `justify-content: flex-end`
- `.message.user` → `flex-direction: row-reverse`
- `.message-avatar` → Same as bot (reversed position by flex-direction)
- `.message-content` → flex column, gap: 0.5rem
- `.message-bubble` → padding: 0.875rem 1.125rem

## Typing Indicator

```
┌─────────────────────────────────────────────────────────┐
│                                                           │
│  🤖 ┌──────────────────────────┐                        │
│     │ IndiAI is typing [•••]    │                        │
│     └──────────────────────────┘                        │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

**Matches message structure exactly:**
- Same wrapper alignment (left)
- Same avatar styling
- Same gap and spacing
- Same max-width (68%)

## Responsive Breakpoints

### Desktop (>768px)
- Message max-width: **68%**
- Avatar size: **40px**
- Gap: **0.75rem**
- Bubble padding: **0.875rem 1.125rem**

### Tablet (768px - 481px)
- Message max-width: **85%**
- Avatar size: **40px** (unchanged)
- Gap: **0.75rem** (unchanged)
- Bubble padding: **0.75rem 1rem**
- Font size: **0.9rem**

### Mobile (<480px)
- Message max-width: **90%**
- Avatar size: **32px** ⬇️
- Gap: **0.5rem** ⬇️
- Bubble padding: **0.75rem 0.875rem**
- Font size: **0.875rem**

## Animation Timeline

```
Message Enters:
0ms     ┌─────────────────┐
        │ opacity: 0      │
        │ scale: 0.96     │
        │ translateY: 12px│
        └─────────────────┘
           ↓ (350ms ease-out)
350ms   ┌─────────────────┐
        │ opacity: 1      │
        │ scale: 1        │
        │ translateY: 0   │
        └─────────────────┘
```

**Cubic-bezier:** `0.4, 0, 0.2, 1` (smooth deceleration - natural easing)

## Color & Theme

### Dark Theme (Default)
- User bubble: `rgba(102, 126, 234, 0.15)` (primary with 15% opacity)
- AI bubble: `rgba(26, 26, 46, 0.7)` (dark with 70% opacity)
- Backdrop filter: `blur(8px)`
- Avatar backgrounds: Primary/secondary gradients

### Light Theme
- User bubble: Similar with light mode colors
- AI bubble: Light background with subtle border
- Enhanced contrast for readability

## Spacing System

```
Vertical Rhythm:
[Message] 1.5rem [Message] 1.5rem [Message]

Horizontal (Message):
[Avatar 40px] 0.75rem [Bubble max 68%] [Gap] [Meta]
                                        0.5rem

Horizontal (Mobile):
[Avatar 32px] 0.5rem [Bubble max 90%]
```

## Flex Layout Diagram

```
.message-wrapper (width: 100%, flex)
├── .message-wrapper.user-msg (justify-content: flex-end)
└── .message-wrapper.bot-msg (justify-content: flex-start)
    │
    └── .message (gap: 0.75rem, max-width: 68%, flex)
        ├── .message-avatar (40px, flex-shrink: 0)
        │
        └── .message-content (flex column)
            ├── .message-bubble (padding, backdrop-filter)
            │   └── .message-text (content)
            │
            └── .message-meta (flex, justify-content varies)
                ├── .message-time
                └── .message-tools (bot only)
```

## No Breaking Changes

✅ All changes are CSS-only  
✅ HTML structure remains backward compatible  
✅ JavaScript unchanged (except message wrapper class)  
✅ Animations use GPU-accelerated properties  
✅ No performance degradation  

## Key Improvements

1. **Structural Clarity**: Clear [Avatar] [Bubble] [Meta] layout
2. **Consistent Spacing**: Identical gaps and margins throughout
3. **Professional Polish**: Industry-standard message framing (ChatGPT/Claude level)
4. **Responsive Design**: Graceful degradation on mobile
5. **Animation**: Smooth, natural entry transitions
6. **Accessibility**: Proper semantic structure and contrast
7. **Maintainability**: CSS-based, easy to customize colors/spacing
