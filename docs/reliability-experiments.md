# DeployShield Reliability Experiments

## Experiment 001: Dependency Outage

Objective:
Evaluate the impact of Payment Service unavailability.

Method:
Gracefully terminate the Payment Service.

Results:
- Remaining services reported healthy.
- Customer checkout returned HTTP 503.
- Restarting Payment Service restored checkout.

Conclusion:
Individual service health does not guarantee
end-to-end transaction availability.

## Experiment 002: Business Regression

Objective:
Evaluate a faulty Payment Service release.

Method:
Deploy v2 with deliberately broken payment logic.

Results:
- Payment health endpoint returned HTTP 200.
- Payment business status returned failed.
- Customer checkout returned HTTP 502.
- Rolling back to v1 restored checkout.

Conclusion:
Basic health checks cannot detect every
business logic regression.

## Limitations

- Simulated payment transactions.
- Manual deployment and rollback.
- No automated decision engine yet.
