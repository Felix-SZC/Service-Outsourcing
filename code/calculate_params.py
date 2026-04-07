import sys
import os
from pathlib import Path

# Add ultralytics to sys.path
ultralytics_path = r"d:\学习\比赛\大二\大二下\服务外包\Service-Outsourcing\code\ultralytics"
sys.path.append(ultralytics_path)

try:
    from ultralytics.nn.tasks import DetectionModel
    from ultralytics.utils.torch_utils import model_info
    import yaml

    yaml_path = r"d:\学习\比赛\大二\大二下\服务外包\Service-Outsourcing\code\ultralytics\ultralytics\cfg\models\26\yolo26-p2-mseaf.yaml"

    def get_model_info_for_scale(scale_name):
        print(f"\n--- Scale {scale_name} ---")
        with open(yaml_path, 'r', encoding='utf-8') as f:
            yaml_content = yaml.safe_load(f)
        
        nc = 7 # Merged dataset
        ch = 3
        # In DetectionModel, scaling happens during parsing.
        # It takes the 'scale' from the yaml header by default.
        # We need to temporarily modify the yaml or pass the scale factors.
        
        # Let's create a temp yaml with ONLY the desired scale as 'n' (the default)
        temp_yaml_path = f"temp_{scale_name}.yaml"
        yaml_content['scales'] = { 'n': yaml_content['scales'][scale_name] }
        with open(temp_yaml_path, 'w', encoding='utf-8') as f:
            yaml.dump(yaml_content, f)
        
        try:
            model = DetectionModel(cfg=temp_yaml_path, ch=ch, nc=nc, verbose=False)
            model_info(model)
        finally:
            if os.path.exists(temp_yaml_path):
                os.remove(temp_yaml_path)

    get_model_info_for_scale('n')
    get_model_info_for_scale('s')
    get_model_info_for_scale('m')

except Exception as e:
    import traceback
    traceback.print_exc()
