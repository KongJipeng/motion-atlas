"use strict";

const english = {
  "Motion Atlas · 动作浏览器": "Motion Atlas · Motion viewer",
  "关闭": "Close",
  "动作库": "Library",
  "数据来源": "Data source",
  "平地训练筛选": "Flat-ground screening",
  "搜索动作名称或类别": "Search by name or category",
  "搜索动作": "Search motions",
  "类别": "Category",
  "全部类别": "All categories",
  "全部方向": "All versions",
  "原始": "Original",
  "镜像": "Mirrored",
  "全部": "All",
  "常规平地": "Flat ground",
  "依赖环境": "Needs support",
  "待复核": "To review",
  "原片": "Source",
  "读取索引中": "Loading index…",
  "动作索引读取失败": "Could not load the index",
  "没有匹配的动作": "No matching motions",
  "时长": "Duration",
  "上一页": "Previous page",
  "下一页": "Next page",
  "打开动作库": "Open library",
  "查看源文件与动作信息": "View source files and motion details",
  "对照": "Compare",
  "人体": "Human",
  "机器人": "Robot",
  "mjviser 3D 视图": "mjviser 3D view",
  "人体 · BVH": "Human · BVH",
  "G1 文件版本": "G1 track",
  "相机视角": "Camera view",
  "斜视": "Oblique",
  "正视": "Front",
  "侧视": "Side",
  "重置相机 (R)": "Reset camera (R)",
  "根节点居中，关闭后显示实际水平位移": "Center the root. Turn off to see horizontal travel.",
  "地面网格": "Ground grid",
  "正在载入动作…": "Loading motion…",
  "拖动旋转": "Drag to orbit",
  "滚轮缩放": "Scroll to zoom",
  "右键平移": "Right-drag to pan",
  "连接中": "Connecting…",
  "正在重连": "Reconnecting…",
  "正在重新连接": "Reconnecting…",
  "根节点居中": "Root centered",
  "保留位移": "Root travel",
  "骨盆高度": "Pelvis height",
  "播放进度": "Playback position",
  "帧": "Frame",
  "跳转到帧": "Go to frame",
  "上一帧 (←)": "Previous frame (←)",
  "下一帧 (→)": "Next frame (→)",
  "播放 / 暂停 (空格)": "Play / pause (Space)",
  "设定区间起点，再次点击设定终点": "Mark start, then click again to mark end",
  "标记区间起点 (B)": "Mark loop start (B)",
  "设终点": "Set B",
  "清除": "Clear",
  "循环播放": "Loop playback",
  "倍速": "Speed",
  "动作信息": "Motion details",
  "动作": "Motion",
  "原片筛选结果（未独立评估 N2 窗口）": "Source screening (N2 windows were not evaluated separately)",
  "G1 轨迹 · 各项最长连续时段": "G1 trajectory · Longest interval per condition",
  "原始动作标注": "Original annotation",
  "人体 BVH": "Human BVH",
  "原片起点": "Start in source clip",
  "帧率": "Frame rate",
  "按 50 Hz 播放（索引未标注）": "Assumed 50 Hz (not specified in the index)",
  "快捷键": "Shortcuts",
  "空格 播放或暂停　← / → 逐帧　B 标记区间　R 重置视角": "Space play / pause · ← / → step · B set loop · R reset camera",
  "离地": "Airborne",
  "质心偏出支撑区": "Center of mass outside support area",
  "低位屈膝": "Low crouch",
  "复核后纳入常规平地": "Approved for flat ground after review",
  "复核后列为依赖环境": "Marked as needing support after review",
  "梯子承重或沿梯滑降": "Supported by or sliding down a ladder",
  "上下楼梯或沿台阶滑降": "Using stairs or sliding down steps",
  "上下高台、跳上箱体或从高处落下": "Stepping onto a platform, jumping onto a box or dropping from height",
  "边缘行走时出现持续抬高的支撑面": "Walking along an edge on a raised surface",
  "沿边缘平衡，支撑面高度变化不明确": "Balancing along an edge with unclear changes in elevation",
  "借助手撑障碍物翻越": "Vaulting with hands on an obstacle",
  "借助箱体承托手脚完成训练动作": "Exercising with hands or feet on a box",
  "悬空姿态或游泳，地面无法提供对应支撑": "Suspended or swimming pose requiring external support",
  "踩墙或借墙反弹": "Stepping on or pushing off a wall",
  "坐卧在家具上或从座椅起身": "Sitting or lying on furniture, or rising from a seat",
  "坐姿标注与人体骨盆悬高、双脚前移的姿态相符": "Seated annotation matches the elevated pelvis and feet forward",
  "疑似借座面支撑，动作说明和轨迹证据不足": "Possible seat support with insufficient evidence",
  "坐到地面或跪坐，无额外坐具证据": "Floor sitting or kneeling with no evidence of a seat",
  "大物体提供反力，低速时质心持续偏出支撑范围": "Braced against an object with sustained imbalance at low speed",
  "借助拐杖起身或移动时出现支撑缺口": "Crutches provide support while standing up or moving",
  "使用拐杖，无法确定是否承重": "Crutches present with unclear load bearing",
  "按常规训练规则排除靠墙姿态及其过渡动作": "Wall leans and transitions excluded from flat-ground training",
  "按常规训练规则排除单拐或双拐行走及其过渡动作": "Crutch walking and transitions excluded from flat-ground training",
  "有用力推顶的描述，反力大小不明": "Forceful pushing described with unknown reaction force",
  "涉及高台，具体承重方式不明": "Platform present with unclear support",
  "持续离地或悬停，可能是高度基准或重定向问题": "Prolonged airtime or hovering, possibly due to height calibration or retargeting",
  "低速时质心长时间超出支撑范围，需区分外力与重定向误差": "Sustained imbalance at low speed. Check for external forces or retargeting errors.",
  "无手支撑跨跳，短暂腾空": "Brief jump without hand support",
  "涉及物品或场景，未见额外身体支撑证据": "Object or scene interaction with no evidence of extra support",
  "未发现依赖额外支撑的证据": "No evidence of extra support",
  "动作编号无效": "Invalid motion ID",
  "当前动作不含所选数据": "Selected track unavailable for this motion",
  "无法识别操作": "Unknown command",
  "G1 关节顺序与 GMR 和 IsaacLab 映射不一致": "G1 joint order does not match the GMR and IsaacLab mapping",
  "动作关节与模型不匹配": "Motion joints do not match the model",
  "不支持的 PKL 类型": "Unsupported PKL type",
  "G1 CSV 表头错误": "Invalid G1 CSV header",
  "G1 CSV 帧号不连续": "Nonconsecutive G1 CSV frame numbers",
  "BVH 时间范围与索引不匹配": "BVH time range does not match the index",
  "BVH 帧数据无效": "Invalid BVH frame data",
  "不支持的 BVH 通道": "Unsupported BVH channel",
  "缺少 Hips": "Missing Hips joint",
  "机器人帧数或维度不符": "Unexpected robot frame count or shape",
  "根节点四元数无效": "Invalid root quaternion",
  "没有可用的动作数据": "No motion data available",
};

const languageKey = "motion-atlas.lang";
function preferredLanguage() {
  const requested = new URLSearchParams(location.search).get("lang");
  if (["en", "zh"].includes(requested)) return requested;
  try {
    const saved = localStorage.getItem(languageKey);
    if (["en", "zh"].includes(saved)) return saved;
  } catch {}
  return navigator.language.toLowerCase().startsWith("zh") ? "zh" : "en";
}
let language = preferredLanguage();
function t(text) {
  if (language !== "en" || !text) return text;
  if (Object.hasOwn(english, text)) return english[text];
  return text.replace(/离地|质心偏出支撑区|低位屈膝|^机器人帧数或维度不符|^复核后列为依赖环境(?=（)/g, key => english[key])
    .replace(/（(.+)）$/, " ($1)");
}

// Capture only the initial markup. Names, paths and annotations come from the dataset.
const staticLabels = [];
const walker = document.createTreeWalker(document, NodeFilter.SHOW_TEXT);
for (let node = walker.nextNode(); node; node = walker.nextNode()) {
  const original = node.data, label = original.trim();
  if (Object.hasOwn(english, label)) staticLabels.push(() => node.data = original.replace(label, t(label)));
}
for (const attr of ["title", "aria-label", "placeholder"]) {
  for (const element of document.querySelectorAll("[" + attr + "]")) {
    const label = element.getAttribute(attr);
    staticLabels.push(() => element.setAttribute(attr, t(label)));
  }
}
function translatePage() {
  document.documentElement.lang = language === "en" ? "en" : "zh-CN";
  for (const update of staticLabels) update();
  const button = document.getElementById("language");
  button.lang = language === "en" ? "zh-CN" : "en";
  button.querySelector("span").textContent = language === "en" ? "中文" : "EN";
  button.title = language === "en" ? "切换到中文" : "Switch to English";
  button.setAttribute("aria-label", button.title);
}
translatePage();
