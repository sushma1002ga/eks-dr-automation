import boto3
import subprocess
from config import *

sns = boto3.client("sns")
s3 = boto3.client("s3")

# ---------------------------
# ALERT FUNCTION
# ---------------------------
def send_alert(message):
    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject="DR ALERT - Kubernetes Failure",
        Message=message
    )

# ---------------------------
# CHECK CLUSTER HEALTH
# ---------------------------
def check_pods():
    try:
        output = subprocess.check_output(
            ["kubectl", "get", "pods", "-n", NAMESPACE]
        )
        return True
    except:
        return False

# ---------------------------
# RESTART APPLICATION
# ---------------------------
def restart_deployment():
    subprocess.call([
        "kubectl",
        "rollout",
        "restart",
        f"deployment/{APP_NAME}",
        "-n",
        NAMESPACE
    ])

# ---------------------------
# SWITCH TO DR CLUSTER
# ---------------------------
def switch_to_dr():
    subprocess.call([
        "aws",
        "eks",
        "update-kubeconfig",
        "--region",
        DR_REGION,
        "--name",
        DR_CLUSTER
    ])

    subprocess.call([
        "kubectl",
        "apply",
        "-f",
        "/tmp/backup.yaml"
    ])

# ---------------------------
# MAIN HANDLER
# ---------------------------
def lambda_handler(event, context):

    print("DR Lambda Triggered")

    # STEP 1: CHECK PRIMARY CLUSTER
    healthy = check_pods()

    if healthy:
        print("Cluster Healthy")
        return {"status": "OK"}

    send_alert("Primary cluster unhealthy")

    # STEP 2: TRY RESTART
    restart_deployment()

    if check_pods():
        send_alert("Recovered in primary cluster")
        return {"status": "RECOVERED"}

    # STEP 3: FAILOVER TO DR
    send_alert("Switching to DR region")

    switch_to_dr()

    send_alert("DR ACTIVATED SUCCESSFULLY")

    return {"status": "DR ACTIVATED"}
