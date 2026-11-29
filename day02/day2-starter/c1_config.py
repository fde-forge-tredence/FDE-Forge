# c1_config.py  (legacy: make it fail loudly)
import json

def read_config(path):
    try:
        with open(path) as f:
            return json.load(f)
    except:
        print("config problem")
        return {}
