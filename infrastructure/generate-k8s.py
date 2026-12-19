from pathlib import Path

services = {
    "payments": (8000, {}),
    "inventory": (8001, {}),
    "orders": (8002, {
        "PAYMENT_URL": "http://payments:8000",
        "INVENTORY_URL": "http://inventory:8001"
    }),
    "gateway": (8003, {
        "ORDER_URL": "http://orders:8002"
    })
}

output = Path("k8s/base")
output.mkdir(parents=True, exist_ok=True)

for name, (port, variables) in services.items():
    env = ""
    if variables:
        env = "          env:\n"
        for key, value in variables.items():
            env += f'            - name: {key}\n'
            env += f'              value: "{value}"\n'

    manifest = f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: {name}
  namespace: deployshield
spec:
  replicas: 1
  selector:
    matchLabels:
      app: {name}
  template:
    metadata:
      labels:
        app: {name}
    spec:
      containers:
        - name: {name}
          image: deployshield/{name}:1.0.0
          imagePullPolicy: Never
          args: ["main:app", "--host", "0.0.0.0", "--port", "{port}"]
          ports:
            - containerPort: {port}
{env}          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              cpu: 300m
              memory: 192Mi
          readinessProbe:
            httpGet:
              path: /health
              port: {port}
            initialDelaySeconds: 2
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /health
              port: {port}
            initialDelaySeconds: 5
            periodSeconds: 10
          securityContext:
            runAsNonRoot: true
            runAsUser: 10001
            allowPrivilegeEscalation: false
            capabilities:
              drop: ["ALL"]
---
apiVersion: v1
kind: Service
metadata:
  name: {name}
  namespace: deployshield
spec:
  selector:
    app: {name}
  ports:
    - port: {port}
      targetPort: {port}
  type: ClusterIP
"""
    path = output / f"{name}.yaml"
    path.write_text(manifest)
    print(f"Generated: {path}")
