import cv2
import os

def convert_to_h264(input_path):
    if not os.path.exists(input_path):
        print(f"找不到文件: {input_path}")
        return

    # 生成新文件名，比如 vedio2_web.mp4
    output_path = input_path.rsplit('.', 1)[0] + "_web.mp4"
    
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"无法打开视频: {input_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"正在转换 {input_path} -> {output_path}")
    print(f"分辨率: {w}x{h}, FPS: {fps}")

    # 使用 avc1 (H.264) 编码器
    fourcc = cv2.VideoWriter_fourcc(*'avc1')
    writer = cv2.VideoWriter(output_path, fourcc, fps, (w, h))

    if not writer.isOpened():
        print("错误: 无法初始化 avc1 编码器。请确认电脑已配置 openh264。")
        cap.release()
        return

    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    current_frame = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        writer.write(frame)
        current_frame += 1
        if current_frame % 50 == 0:
            print(f"进度: {current_frame}/{frame_count} 帧", end='\r')

    cap.release()
    writer.release()
    print(f"\n转换完成！已保存为: {output_path}")

if __name__ == "__main__":
    # 需要转换的视频路径
    videos = [
        r"D:\学习\比赛\大二\大二下\服务外包\素材\web\vedio2.mp4",
        r"D:\学习\比赛\大二\大二下\服务外包\素材\web\vedio3.mp4"
    ]
    
    for v in videos:
        convert_to_h264(v)
    
    print("\n所有视频处理完毕，你可以使用带 '_web.mp4' 后缀的视频进行网页测试了！")
