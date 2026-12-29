
# ADR-0001: Modular Monolith Architecture

## Status
Accepted

## Context

CAPITRA requires several business domains:

- Market data
- Instruments
- Virtual investing
- Portfolio analytics
- Learning
- Decision intelligence

Independent microservices would introduce unnecessary
deployment, networking and operational complexity
at the current development stage.

## Decision

Use a modular monolith built with FastAPI.

Each business domain will have clearly defined
responsibilities and interfaces.

## Consequences

### Advantages
- Simpler deployment
- Easier local development
- Centralised transaction management
- Clear separation of business logic
- Easier integration testing

### Trade-offs
- Modules share one deployment lifecycle
- Module boundaries must be enforced through code organisation
- Future extraction into services may require additional work

## Future Consideration

Reconsider service extraction only when operational
or scaling requirements justify it.
