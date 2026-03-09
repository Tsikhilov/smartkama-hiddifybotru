# from config import *
# from Utils.utils import *
import json
import logging
from urllib.parse import urlparse
import datetime
import requests
from config import API_PATH
import Utils


# Document: https://github.com/hiddify/hiddify-config/discussions/3209
# Updated for Hiddify 12.1.0b5 compatibility



def select(url, endpoint="/user/"):
    """Get all users from Hiddify panel"""
    try:
        response = requests.get(url + endpoint, timeout=30)
        res = Utils.utils.dict_process(url, Utils.utils.users_to_dict(response.json()))
        return res
    except Exception as e:
        logging.error("API error: %s" % e)
        return None

def find(url, uuid, endpoint="/user/"):
    """Find user by UUID"""
    try:
        response = requests.get(url + endpoint, data={"uuid": uuid}, timeout=30)
        jr = response.json()
        if len(jr) != 1:
            # Search for uuid
            for user in jr:
                if user['uuid'] == uuid:
                    return user
            return None
        return jr[0]
    except Exception as e:
        logging.error("API error: %s" % e)
        return None

def insert(url, name, usage_limit_GB, package_days, last_reset_time=None, added_by_uuid=None, mode="no_reset",
            last_online="1-01-01 00:00:00", telegram_id=None,
            comment=None, current_usage_GB=0, start_date=None, endpoint="/user/"):
    """Create new user in Hiddify panel"""
    import uuid
    uuid = str(uuid.uuid4())
    added_by_uuid = urlparse(url).path.split('/')[2]
    last_reset_time = datetime.datetime.now().strftime("%Y-%m-%d")

    data = {
        "uuid": uuid,
        "name": name,
        "usage_limit_GB": usage_limit_GB,
        "package_days": package_days,
        "added_by_uuid": added_by_uuid,
        "last_reset_time": last_reset_time,
        "mode": mode,
        "last_online": last_online,
        "telegram_id": telegram_id,
        "comment": comment,
        "current_usage_GB": current_usage_GB,
        "start_date": start_date
    }
    jdata = json.dumps(data)
    try:
        response = requests.post(url + endpoint, data=jdata, headers={'Content-Type': 'application/json'}, timeout=30)
        if response.status_code in [200, 201]:
            return uuid
        else:
            logging.error(f"API insert error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        logging.error("API error: %s" % e)
        return None

def update(url, uuid, endpoint="/user/", **kwargs):
    """Update user in Hiddify panel"""
    try:
        # use api.insert to update, replace new data with old data
        user = find(url, uuid)
        if not user:
            return None
        for key in kwargs:
            user[key] = kwargs[key]
        response = requests.post(url + endpoint, data=json.dumps(user),
                                    headers={'Content-Type': 'application/json'}, timeout=30)
        if response.status_code in [200, 201]:
            return uuid
        else:
            logging.error(f"API update error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        logging.error("API error: %s" % e)
        return None

def delete(url, uuid, endpoint="/user/"):
    """Delete user from Hiddify panel"""
    try:
        response = requests.delete(f"{url}{endpoint}{uuid}/", timeout=30)
        return response.status_code in [200, 204]
    except Exception as e:
        logging.error("API delete error: %s" % e)
        return False

def get_panel_status(url):
    """Get Hiddify panel status"""
    try:
        response = requests.get(f"{url}/status/", timeout=10)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        logging.error("API status error: %s" % e)
        return None
