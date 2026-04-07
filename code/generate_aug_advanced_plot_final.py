import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import random

# 设置中文字体，防止 matplotlib 乱码
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

def augment_hsv(img, hgain=0.015, sgain=0.7, vgain=0.4):
    r = np.random.uniform(-1, 1, 3) * [hgain, sgain, vgain] + 1
    hue, sat, val = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2HSV))
    dtype = img.dtype
    x = np.arange(0, 256, dtype=r.dtype)
    lut_hue = ((x * r[0]) % 180).astype(dtype)
    lut_sat = np.clip(x * r[1], 0, 255).astype(dtype)
    lut_val = np.clip(x * r[2], 0, 255).astype(dtype)
    im_hsv = cv2.merge((cv2.LUT(hue, lut_hue), cv2.LUT(sat, lut_sat), cv2.LUT(val, lut_val)))
    cv2.cvtColor(im_hsv, cv2.COLOR_HSV2BGR, dst=img)
    return img

def random_affine(img, degrees=10, translate=0.1, scale=0.5):
    h, w = img.shape[:2]
    R = np.eye(3)
    a = random.uniform(-degrees, degrees)
    s = random.uniform(1 - scale, 1 + scale)
    R[:2] = cv2.getRotationMatrix2D(angle=a, center=(w / 2, h / 2), scale=s)
    T = np.eye(3)
    T[0, 2] = random.uniform(0.5 - translate, 0.5 + translate) * w - w / 2
    T[1, 2] = random.uniform(0.5 - translate, 0.5 + translate) * h - h / 2
    M = T @ R
    img_warped = cv2.warpAffine(img, M[:2], dsize=(w, h), borderValue=(114, 114, 114))
    return img_warped

def create_mosaic_multi(imgs):
    h, w = imgs[0].shape[:2]
    mosaic_img = np.full((h * 2, w * 2, 3), 114, dtype=np.uint8)
    xc, yc = int(random.uniform(w * 0.5, w * 1.5)), int(random.uniform(h * 0.5, h * 1.5))
    
    aug_imgs = [random_affine(augment_hsv(img.copy())) for img in imgs]
    
    # Top-Left
    h0, w0 = aug_imgs[0].shape[:2]
    x1a, y1a, x2a, y2a = max(xc - w0, 0), max(yc - h0, 0), xc, yc 
    x1b, y1b, x2b, y2b = w0 - (x2a - x1a), h0 - (y2a - y1a), w0, h0
    mosaic_img[y1a:y2a, x1a:x2a] = aug_imgs[0][y1b:y2b, x1b:x2b]
    # Top-Right
    h1, w1 = aug_imgs[1].shape[:2]
    x1a, y1a, x2a, y2a = xc, max(yc - h1, 0), min(xc + w1, w * 2), yc
    x1b, y1b, x2b, y2b = 0, h1 - (y2a - y1a), min(w1, x2a - x1a), h1
    mosaic_img[y1a:y2a, x1a:x2a] = aug_imgs[1][y1b:y2b, x1b:x2b]
    # Bottom-Left
    h2, w2 = aug_imgs[2].shape[:2]
    x1a, y1a, x2a, y2a = max(xc - w2, 0), yc, xc, min(h * 2, yc + h2)
    x1b, y1b, x2b, y2b = w2 - (x2a - x1a), 0, w2, min(y2a - y1a, h2)
    mosaic_img[y1a:y2a, x1a:x2a] = aug_imgs[2][y1b:y2b, x1b:x2b]
    # Bottom-Right
    h3, w3 = aug_imgs[3].shape[:2]
    x1a, y1a, x2a, y2a = xc, yc, min(xc + w3, w * 2), min(h * 2, yc + h3)
    x1b, y1b, x2b, y2b = 0, 0, min(w3, x2a - x1a), min(y2a - y1a, h3)
    mosaic_img[y1a:y2a, x1a:x2a] = aug_imgs[3][y1b:y2b, x1b:x2b]
    
    return cv2.resize(mosaic_img, (w, h))

def patch_zoom(img):
    h, w = img.shape[:2]
    crop_h, crop_w = int(h * 0.4), int(w * 0.4)
    start_x = random.randint(int(w*0.1), int(w*0.5))
    start_y = random.randint(int(h*0.1), int(h*0.5))
    patch = img[start_y:start_y+crop_h, start_x:start_x+crop_w]
    zoomed = cv2.resize(patch, (w, h), interpolation=cv2.INTER_LINEAR)
    return zoomed

def motion_blur(img, degree=15, angle=45):
    """高级增强 2: 模拟无人机高速飞行时的动态模糊 (Motion Blur)"""
    # 既然不用 Copy-Paste，无人机航拍非常典型的痛点是由于风或者高速飞行导致的动态模糊
    img_blur = img.copy()
    
    # 生成运动模糊核
    M = cv2.getRotationMatrix2D((degree / 2, degree / 2), angle, 1)
    motion_blur_kernel = np.diag(np.ones(degree))
    motion_blur_kernel = cv2.warpAffine(motion_blur_kernel, M, (degree, degree))
    motion_blur_kernel = motion_blur_kernel / degree
    
    blurred = cv2.filter2D(img_blur, -1, motion_blur_kernel)
    # 将其转换回来
    cv2.normalize(blurred, blurred, 0, 255, cv2.NORM_MINMAX)
    return blurred

def add_light_fog_haze(img, severity=0.25):
    h, w = img.shape[:2]
    fog_color = np.array([220, 220, 220], dtype=np.float32)
    noise = np.random.normal(loc=0, scale=0.5, size=(h, w)).astype(np.float32)
    noise = cv2.GaussianBlur(noise, (51, 51), 0)
    noise = (noise - noise.min()) / (noise.max() - noise.min())
    alpha = (noise * severity + severity * 0.3).reshape(h, w, 1)
    alpha = np.clip(alpha, 0, 0.5)
    foggy = img.astype(np.float32) * (1 - alpha) + fog_color * alpha
    return foggy.astype(np.uint8)

# ---------------- 执行流程 ----------------
img_dir = r"d:\学习\比赛\大二\大二下\服务外包\Service-Outsourcing\code\datasets\datasets\VisDrone\images\train"
img_name = "0000072_05827_d_0000009.jpg"
img_path = os.path.join(img_dir, img_name)

if not os.path.exists(img_path):
    print("找不到主测试图片，请检查路径:", img_path)
else:
    random.seed(42)
    np.random.seed(42)
    
    all_imgs = [f for f in os.listdir(img_dir) if f.endswith('.jpg')]
    extra_img_names = random.sample([f for f in all_imgs if f != img_name], 3)
    extra_img_paths = [os.path.join(img_dir, f) for f in extra_img_names]
    
    img_orig = cv2.imread(img_path)
    h, w = img_orig.shape[:2]
    extra_imgs = [cv2.resize(cv2.imread(p), (w, h)) for p in extra_img_paths]
    
    img_orig_rgb = cv2.cvtColor(img_orig, cv2.COLOR_BGR2RGB)
    
    img_base_aug = random_affine(augment_hsv(img_orig.copy()))
    img_base_aug_rgb = cv2.cvtColor(img_base_aug, cv2.COLOR_BGR2RGB)
    
    mosaic_imgs = [img_orig.copy()] + extra_imgs
    img_mosaic = create_mosaic_multi(mosaic_imgs)
    img_mosaic_rgb = cv2.cvtColor(img_mosaic, cv2.COLOR_BGR2RGB)
    
    img_patch_zoom = patch_zoom(img_orig.copy())
    img_patch_zoom_rgb = cv2.cvtColor(img_patch_zoom, cv2.COLOR_BGR2RGB)
    
    # 替换为动态模糊 (Motion Blur)
    img_motion_blur = motion_blur(img_orig.copy(), degree=20, angle=30)
    img_motion_blur_rgb = cv2.cvtColor(img_motion_blur, cv2.COLOR_BGR2RGB)
    
    img_fog = add_light_fog_haze(img_orig.copy())
    img_fog_rgb = cv2.cvtColor(img_fog, cv2.COLOR_BGR2RGB)

    fig, axes = plt.subplots(3, 2, figsize=(12, 10), gridspec_kw={'wspace': 0.05, 'hspace': 0.15})
    
    titles = [
        "1. Original (原始航拍图像)",
        "2. Basic Aug (HSV变换+几何扰动)",
        "3. Mosaic (多图马赛克拼接)",
        "4. Patch Zoom (局部缩放增强)",
        "5. Motion Blur (飞行动态模糊模拟)",
        "6. Weather Sim (高空气象模拟)"
    ]
    
    images = [
        img_orig_rgb, img_base_aug_rgb, 
        img_mosaic_rgb, img_patch_zoom_rgb, 
        img_motion_blur_rgb, img_fog_rgb
    ]
    
    for i, ax in enumerate(axes.flat):
        ax.imshow(images[i])
        # 将所有字体颜色统一为黑色 (color='black')
        ax.set_title(titles[i], fontsize=13, pad=8, color='black')
        ax.axis('off')
    
    plt.subplots_adjust(left=0.02, right=0.98, top=0.95, bottom=0.02)
    
    output_path = r"d:\学习\比赛\大二\大二下\服务外包\Service-Outsourcing\code\augmentation_advanced_demo_final.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight', pad_inches=0.05)
    print(f"最终版数据增强对比图已保存至: {output_path}")
