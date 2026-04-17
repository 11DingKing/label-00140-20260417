<template>
  <div class="video-detection">
    <el-card class="slide-up">
      <template #header><span class="card-title">视频 / 摄像头检测</span></template>
      <el-tabs v-model="activeTab">
        <el-tab-pane label="视频文件检测" name="file">
          <el-upload
            class="video-uploader"
            drag
            :auto-upload="false"
            :limit="1"
            accept=".mp4,.avi,.mov,.mkv"
            :on-change="handleVideoChange"
          >
            <div v-if="!videoFile" class="upload-placeholder">
              <el-icon :size="48" color="#f59e0b"><VideoCamera /></el-icon>
              <p>拖拽视频文件到此处，或<em>点击上传</em></p>
              <p class="upload-hint">支持 MP4 / AVI / MOV / MKV 格式</p>
            </div>
            <div v-else class="file-info">
              <el-icon :size="32" color="#f59e0b"><VideoCamera /></el-icon>
              <span>{{ videoFile.name }} ({{ (videoFile.size / 1024 / 1024).toFixed(1) }} MB)</span>
            </div>
          </el-upload>
          <div class="detect-options">
            <div class="option-row">
              <span class="option-label">置信度阈值</span>
              <el-slider v-model="confidence" :min="0.1" :max="1" :step="0.05" style="flex:1;" />
              <span class="option-value">{{ confidence.toFixed(2) }}</span>
            </div>
          </div>
          <el-button type="warning" size="large" :loading="detecting" :disabled="!videoFile" @click="startVideoDetection" class="detect-btn">
            <el-icon><VideoCamera /></el-icon> 开始视频分析
          </el-button>
        </el-tab-pane>

        <el-tab-pane label="摄像头实时检测" name="camera">
          <div class="camera-section">
            <div class="camera-preview-wrap">
              <video ref="videoRef" class="camera-video" autoplay playsinline muted />
              <canvas ref="overlayCanvasRef" class="camera-overlay" />
              <canvas ref="canvasRef" class="camera-canvas" />
            </div>
            <div class="detect-options">
              <div class="option-row">
                <span class="option-label">置信度阈值</span>
                <el-slider v-model="cameraConfidence" :min="0.1" :max="1" :step="0.05" style="flex:1;" />
                <span class="option-value">{{ cameraConfidence.toFixed(2) }}</span>
              </div>
              <div class="option-row">
                <span class="option-label">检测间隔</span>
                <el-slider v-model="cameraInterval" :min="500" :max="3000" :step="100" style="flex:1;" />
                <span class="option-value">{{ cameraInterval }}ms</span>
              </div>
            </div>
            <div class="camera-actions">
              <el-button v-if="!cameraStream" type="primary" :loading="cameraStarting" @click="startCamera">
                <el-icon><VideoCamera /></el-icon> 开启摄像头
              </el-button>
              <template v-else>
                <el-button :type="cameraDetecting ? 'danger' : 'success'" @click="toggleCameraDetection">
                  <el-icon><Monitor /></el-icon> {{ cameraDetecting ? '停止实时检测' : '开始实时检测' }}
                </el-button>
                <el-button @click="stopCamera">关闭摄像头</el-button>
              </template>
            </div>
            <div v-if="lastCameraResult" class="camera-result-panel">
              <h4>当前帧检测结果</h4>
              <p class="result-summary">检测到 <strong>{{ lastCameraResult.objectCount }}</strong> 个目标，耗时 {{ lastCameraResult.inferenceTime }}ms</p>
              <div v-if="lastCameraResult.detections?.length" class="det-list">
                <el-tag v-for="(d, i) in lastCameraResult.detections" :key="i" size="small" class="det-tag">
                  {{ d.className }} {{ (d.confidence * 100).toFixed(0) }}%
                </el-tag>
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <div v-if="detecting" class="progress-section slide-up stagger-2">
      <el-card>
        <div class="progress-info">
          <el-icon :size="24" color="#f59e0b" class="spin-icon"><Loading /></el-icon>
          <span>正在分析视频，请稍候...</span>
          <el-progress :percentage="50" :indeterminate="true" :stroke-width="8" status="warning" />
        </div>
      </el-card>
    </div>

    <div v-if="videoResult" class="video-results slide-up stagger-3">
      <el-card>
        <template #header>
          <div class="card-header-row">
            <span class="card-title">视频分析结果</span>
            <el-tag type="warning" round>{{ videoResult.totalObjects }} 个目标</el-tag>
          </div>
        </template>
        <div class="video-meta">
          <div class="meta-item">
            <span class="meta-label">总帧数</span>
            <span class="meta-value">{{ videoResult.totalFrames }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">分析帧数</span>
            <span class="meta-value">{{ videoResult.analyzedFrames }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">视频帧率</span>
            <span class="meta-value">{{ Math.round(videoResult.fps) }} fps</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">模型版本</span>
            <span class="meta-value">{{ videoResult.modelVersion }}</span>
          </div>
        </div>
        <h4 class="section-title">帧检测详情</h4>
        <el-table :data="videoResult.frameResults" stripe size="small" max-height="400">
          <el-table-column prop="frameIndex" label="帧号" width="80" />
          <el-table-column prop="timestamp" label="时间(s)" width="80" />
          <el-table-column prop="objectCount" label="目标数" width="80" />
          <el-table-column prop="inferenceTime" label="耗时(ms)" width="100" />
          <el-table-column label="检测类别" min-width="200">
            <template #default="{ row }">
              <el-tag v-for="det in row.detections.slice(0, 5)" :key="det.className" size="small" class="det-tag">
                {{ det.className }} {{ (det.confidence * 100).toFixed(0) }}%
              </el-tag>
              <span v-if="row.detections.length > 5" class="more-tag">+{{ row.detections.length - 5 }}</span>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { VideoCamera, Loading, Monitor } from '@element-plus/icons-vue'
import { detectionApi } from '@/api/detection'
import { taskApi } from '@/api/task'
import type { UploadFile } from 'element-plus'

const activeTab = ref('file')
const videoFile = ref<File | null>(null)
const confidence = ref(0.25)
const detecting = ref(false)
const videoResult = ref<any>(null)
let videoPollTimer: ReturnType<typeof setInterval> | null = null

// 摄像头实时检测
const videoRef = ref<HTMLVideoElement | null>(null)
const overlayCanvasRef = ref<HTMLCanvasElement | null>(null)
const canvasRef = ref<HTMLCanvasElement | null>(null)
const cameraStream = ref<MediaStream | null>(null)
const cameraStarting = ref(false)
const cameraDetecting = ref(false)
const cameraConfidence = ref(0.25)
const cameraInterval = ref(1500)
const lastCameraResult = ref<any>(null)
let cameraTimer: ReturnType<typeof setInterval> | null = null

function handleVideoChange(file: UploadFile) {
  if (file.raw) {
    videoFile.value = file.raw
    videoResult.value = null
  }
}

function stopVideoPoll() {
  if (videoPollTimer !== null) {
    clearInterval(videoPollTimer)
    videoPollTimer = null
  }
}

async function startVideoDetection() {
  if (!videoFile.value) return
  detecting.value = true
  videoResult.value = null
  stopVideoPoll()

  try {
    const formData = new FormData()
    formData.append('video', videoFile.value)
    formData.append('confidence', confidence.value.toString())

    // 提交任务 — 后端始终走 Celery，立即返回 taskId
    const res: any = await detectionApi.detectVideo(formData)
    if (res.code !== 200) {
      ElMessage.error(res.message || '提交视频检测失败')
      detecting.value = false
      return
    }

    const taskId: number = res.data.taskId
    ElMessage.info('视频检测任务已进入队列，正在处理...')

    // 轮询任务状态（视频处理较慢，间隔 3s）
    videoPollTimer = setInterval(async () => {
      try {
        const statusRes: any = await taskApi.getTaskStatus(taskId)
        if (statusRes.code !== 200) return
        const { status } = statusRes.data

        if (status === 'completed') {
          stopVideoPoll()
          const detailRes: any = await taskApi.getTask(taskId)
          if (detailRes.code === 200) {
            const task = detailRes.data
            const result = task.results?.[0]
            const dj = result?.detectionJson || {}
            videoResult.value = {
              totalFrames: dj.totalFrames ?? task.totalFiles ?? 0,
              analyzedFrames: (dj.frames ?? []).length,
              fps: dj.fps ?? 0,
              totalObjects: result?.objectCount ?? 0,
              modelVersion: task.modelVersion ?? '',
              frameResults: (dj.frames ?? []).slice(0, 50),
            }
            ElMessage.success(`视频分析完成，共检测到 ${videoResult.value.totalObjects} 个目标`)
          }
          detecting.value = false
        } else if (status === 'failed') {
          stopVideoPoll()
          ElMessage.error('视频检测任务失败，请重试')
          detecting.value = false
        }
      } catch {
        // 轮询网络异常暂不中断
      }
    }, 3000)
  } catch {
    ElMessage.error('视频分析请求失败')
    detecting.value = false
    stopVideoPoll()
  }
}

async function startCamera() {
  cameraStarting.value = true
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 1280, height: 720 } })
    cameraStream.value = stream
    if (videoRef.value) videoRef.value.srcObject = stream
  } catch (e) {
    ElMessage.error('无法访问摄像头，请检查权限或使用 HTTPS')
  } finally {
    cameraStarting.value = false
  }
}

function stopCamera() {
  if (cameraTimer) {
    clearInterval(cameraTimer)
    cameraTimer = null
  }
  cameraDetecting.value = false
  cameraStream.value?.getTracks().forEach(t => t.stop())
  cameraStream.value = null
  lastCameraResult.value = null
  drawOverlay(null)
}

/** 在视频画面上绘制检测框，实现“实时检测画面” */
function drawOverlay(result: { detections?: Array<{ bbox: number[]; className: string; confidence: number }>; imageWidth?: number; imageHeight?: number } | null) {
  const video = videoRef.value
  const overlay = overlayCanvasRef.value
  if (!video || !overlay) return
  const w = video.videoWidth
  const h = video.videoHeight
  if (!w || !h) return
  overlay.width = w
  overlay.height = h
  const ctx = overlay.getContext('2d')
  if (!ctx) return
  ctx.clearRect(0, 0, w, h)
  if (!result?.detections?.length) return
  const scaleX = w / (result.imageWidth || w)
  const scaleY = h / (result.imageHeight || h)
  ctx.lineWidth = 3
  ctx.strokeStyle = '#22c55e'
  ctx.fillStyle = '#22c55e'
  ctx.font = 'bold 14px sans-serif'
  for (const d of result.detections) {
    const [x1, y1, x2, y2] = d.bbox
    const sx1 = x1 * scaleX
    const sy1 = y1 * scaleY
    const sw = (x2 - x1) * scaleX
    const sh = (y2 - y1) * scaleY
    ctx.strokeRect(sx1, sy1, sw, sh)
    const label = `${d.className} ${(d.confidence * 100).toFixed(0)}%`
    const tw = ctx.measureText(label).width
    ctx.fillStyle = 'rgba(34, 197, 94, 0.9)'
    ctx.fillRect(sx1, sy1 - 20, tw + 8, 20)
    ctx.fillStyle = '#fff'
    ctx.fillText(label, sx1 + 4, sy1 - 6)
    ctx.fillStyle = '#22c55e'
  }
}

function captureAndDetect() {
  const video = videoRef.value
  const canvas = canvasRef.value
  if (!video || !canvas || !video.videoWidth || video.paused) return
  const w = video.videoWidth
  const h = video.videoHeight
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  ctx.drawImage(video, 0, 0, w, h)
  canvas.toBlob(
    (blob) => {
      if (!blob) return
      const formData = new FormData()
      formData.append('image', new File([blob], 'frame.jpg', { type: 'image/jpeg' }))
      formData.append('confidence', cameraConfidence.value.toString())
      detectionApi.detectSingle(formData).then((res: any) => {
        // axios 拦截器已将 response.data 直接返回，res 即 { code, data, message }
        if (res?.code === 200 && res?.data) {
          lastCameraResult.value = res.data
          drawOverlay(res.data)
        } else {
          lastCameraResult.value = { objectCount: 0, detections: [], inferenceTime: 0 }
          drawOverlay(null)
        }
      }).catch(() => {
        lastCameraResult.value = { objectCount: 0, detections: [], inferenceTime: 0 }
        drawOverlay(null)
      })
    },
    'image/jpeg',
    0.85
  )
}

function toggleCameraDetection() {
  if (cameraDetecting.value) {
    if (cameraTimer) clearInterval(cameraTimer)
    cameraTimer = null
    cameraDetecting.value = false
  } else {
    cameraDetecting.value = true
    captureAndDetect()
    cameraTimer = setInterval(captureAndDetect, cameraInterval.value)
  }
}

onUnmounted(() => {
  stopCamera()
  stopVideoPoll()
})
</script>

<style scoped lang="scss">
.card-title { font-family: var(--font-heading); font-size: var(--text-lg); font-weight: 600; }
.card-header-row { display: flex; justify-content: space-between; align-items: center; }

.video-uploader {
  :deep(.el-upload-dragger) {
    width: 100%; border-radius: var(--radius-lg); border: 2px dashed var(--neutral-300); padding: var(--spacing-8);
    &:hover { border-color: var(--color-accent); }
  }
  .upload-placeholder { text-align: center; em { color: var(--color-accent); font-style: normal; } }
  .upload-hint { font-size: var(--text-xs); color: var(--neutral-400); margin-top: var(--spacing-1); }
  .file-info { display: flex; align-items: center; gap: var(--spacing-3); justify-content: center; font-weight: 500; }
}

.detect-options {
  margin: var(--spacing-4) 0;
  .option-row { display: flex; align-items: center; gap: var(--spacing-3); }
  .option-label { font-size: var(--text-sm); color: var(--neutral-600); white-space: nowrap; font-weight: 500; }
  .option-value { font-family: var(--font-mono); font-size: var(--text-sm); color: var(--color-accent); font-weight: 600; }
}

.detect-btn { width: 100%; height: 48px; font-size: var(--text-base); font-weight: 600; border-radius: var(--radius-lg); }

.progress-section { margin-top: var(--spacing-4); }
.progress-info { display: flex; flex-direction: column; align-items: center; gap: var(--spacing-3); padding: var(--spacing-4); }
.spin-icon { animation: spin 1.5s linear infinite; }
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

.video-results { margin-top: var(--spacing-4); }

.video-meta {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: var(--spacing-3); margin-bottom: var(--spacing-4);
  .meta-item {
    display: flex; flex-direction: column; align-items: center; padding: var(--spacing-3);
    background: var(--neutral-50); border-radius: var(--radius-md);
  }
  .meta-label { font-size: var(--text-xs); color: var(--neutral-500); }
  .meta-value { font-family: var(--font-heading); font-weight: 600; color: var(--neutral-800); margin-top: 2px; }
}

.section-title { font-size: var(--text-sm); font-weight: 600; margin-bottom: var(--spacing-2); color: var(--neutral-700); }
.det-tag { margin: 2px; }
.more-tag { font-size: var(--text-xs); color: var(--neutral-500); margin-left: 4px; }

.camera-section { padding: var(--spacing-2) 0; }
.camera-preview-wrap {
  position: relative;
  width: 100%;
  max-width: 640px;
  margin: 0 auto var(--spacing-4);
  background: var(--neutral-100);
  border-radius: var(--radius-lg);
  overflow: hidden;
  aspect-ratio: 16/10;
}
.camera-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.camera-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
.camera-canvas { display: none; }
.camera-actions { display: flex; gap: var(--spacing-3); margin-bottom: var(--spacing-4); flex-wrap: wrap; }
.camera-result-panel {
  margin-top: var(--spacing-4);
  padding: var(--spacing-4);
  background: var(--neutral-50);
  border-radius: var(--radius-md);
}
.camera-result-panel h4 { margin: 0 0 var(--spacing-2); font-size: var(--text-base); }
.result-summary { margin: 0 0 var(--spacing-2); color: var(--neutral-600); }
.det-list { display: flex; flex-wrap: wrap; gap: 4px; }
</style>
