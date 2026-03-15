"""
Auto-Scaling Manager
VCC Assignment 3 - Allabaksh S (M25AI2123)

Manages EC2 instance lifecycle for the Fibonacci Calculator API.
Launches instances on high load, terminates on low load.
"""

import boto3
import sys
import os

AMI_ID = "ami-0c7217cdde317cfec"  # Ubuntu 22.04 LTS (us-east-1)
INST_TYPE = "t2.micro"
KEY_NAME = "fib-calc-key"
SEC_GROUP_ID = "sg-033d09b042f88d6fd"
REGION = "us-east-1"

INSTANCE_ID_FILE = os.path.join(os.path.dirname(__file__), ".active_instance")


def _save_inst_id(inst_id):
    """Persist active instance ID to a file."""
    with open(INSTANCE_ID_FILE, "w") as f:
        f.write(inst_id)


def _load_inst_id():
    """Load persisted instance ID, or None."""
    if os.path.exists(INSTANCE_ID_FILE):
        with open(INSTANCE_ID_FILE, "r") as f:
            return f.read().strip() or None
    return None


def _clear_inst_id():
    """Remove persisted instance ID file."""
    if os.path.exists(INSTANCE_ID_FILE):
        os.remove(INSTANCE_ID_FILE)


def load_user_data():
    """Read the EC2 startup script from deployment/user_data.sh."""
    script_path = os.path.join(
        os.path.dirname(__file__), "..", "deployment", "user_data.sh"
    )
    with open(script_path, "r") as f:
        return f.read()


def deploy_to_cloud():
    """Launch a new EC2 instance for the Fibonacci API."""
    print(">> Deploying Fibonacci API instance to AWS EC2...")

    ec2 = boto3.client("ec2", region_name=REGION)
    user_data = load_user_data()

    resp = ec2.run_instances(
        ImageId=AMI_ID,
        InstanceType=INST_TYPE,
        KeyName=KEY_NAME,
        SecurityGroupIds=[SEC_GROUP_ID],
        MinCount=1,
        MaxCount=1,
        UserData=user_data,
        TagSpecifications=[
            {
                "ResourceType": "instance",
                "Tags": [
                    {"Key": "Name", "Value": "FibonacciAPI-AutoScaled"},
                    {"Key": "Project", "Value": "VCC-Assignment3-Allabaksh"},
                ],
            }
        ],
    )

    inst_id = resp["Instances"][0]["InstanceId"]
    _save_inst_id(inst_id)
    print(f">> Instance launched: {inst_id}")
    print(">> Waiting for instance to reach running state...")

    waiter = ec2.get_waiter("instance_running")
    waiter.wait(InstanceIds=[inst_id])

    desc = ec2.describe_instances(InstanceIds=[inst_id])
    pub_ip = desc["Reservations"][0]["Instances"][0].get("PublicIpAddress", "N/A")

    print(f">> Instance {inst_id} is running.")
    print(f">> Public IP: {pub_ip}")
    print(f">> API will be available at: http://{pub_ip}:8000/fibonacci/10")

    return inst_id, pub_ip


def terminate_instance(inst_id=None):
    """Terminate the active EC2 instance."""
    target_id = inst_id or _load_inst_id()

    if not target_id:
        print(">> No active instance to terminate.")
        return

    print(f">> Terminating instance {target_id}...")

    ec2 = boto3.client("ec2", region_name=REGION)
    ec2.terminate_instances(InstanceIds=[target_id])

    waiter = ec2.get_waiter("instance_terminated")
    waiter.wait(InstanceIds=[target_id])

    print(f">> Instance {target_id} terminated successfully.")
    _clear_inst_id()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python auto_scale.py [up|down]")
        sys.exit(1)

    action = sys.argv[1].lower()

    if action == "up":
        deploy_to_cloud()
    elif action == "down":
        terminate_instance()
    else:
        print(f">> Unknown action: {action}. Use 'up' or 'down'.")
        sys.exit(1)
