# Data Model

## Entities

### DCFInputs
The set of assumptions required to drive the valuation model. Represents the "knobs" the user can turn.

### DCFOutputs
The calculated results of the DCF model, including the step-by-step components needed for the detailed "Glass Box" visualization.

## Relationships

- **DCFInputs** produces **DCFOutputs** (via calculation)
