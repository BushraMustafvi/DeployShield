# Deployment Safety Experiment Results

| Scenario | Stable success | Candidate success | Decision |
|---|---:|---:|---|
| Faulty release | 100% | 0% | ROLLBACK |
| Recovered candidate | 100% | 100% | PROMOTE |
| Shared dependency failure | 0% | 0% | PAUSE |
| Healthy release | 100% | 100% | PROMOTE |
