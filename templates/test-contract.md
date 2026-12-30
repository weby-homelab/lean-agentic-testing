# Test Contract Template

- **Requirement / Source**: `<issue / ADR / user requirement>`
- **Risk Level**: `<low | medium | high | critical>`
- **Selected Test Level / Tier**: `<L0–L4 / T0–T7>`
- **Existing Coverage**: `<existing test file(s) or none>`

## Contract

- **Initial State**: `<preconditions, state, fixtures>`
- **Input**: `<parameters, payload, boundary values>`
- **Action**: `<single behavior invoked>`
- **Expected Result**: `<independent oracle output/return value>`
- **Expected Side Effects**: `<persisted state, emitted events, files written>`
- **Forbidden Side Effects**: `<no partial write, no secret leak, no silent fallback, no unauthorized mutation>`
- **Failure Behavior**: `<exact exception, error code, status, rollback invariant>`

## Verification Evidence

- **RED command & failure reason**: `<behavioral failure, not import/setup error>`
- **GREEN command & exit code**: `<pass receipt>`
- **Impact checks**: `<dependent modules / final gate>`
