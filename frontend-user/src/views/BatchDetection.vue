<template>
  <div class="batch-detection">
    <el-card class="slide-up">
      <template #header><span class="card-title">批量图片检测</span></template>
      <el-upload
        ref="uploadRef"
        class="batch-uploader"
        drag
        multiple
        :auto-upload="false"
        :limit="10"
        accept=".jpg,.jpeg,.png,.bmp,.webp,.tiff"
        :file-list="fileList"
        :on-change="handleChange"
        :on-remove="handleRemove"
        :on-exceed="() => ElMessage.warning('最多上传10张图片')"
        list-type="picture"
      >
        <div class="upload-placeholder">
          <el-icon :size="48" color="#06b6d4"><UploadFilled /></el-icon>
          <p>拖拽多张图片到此处，或<em>点击上传</em></p>
          <p class="upload-hint">支持同时上传最多 10 张图片</p>
        </div>
      </el-upload>
      <div class="detect-options">
        <div class="option-row">
          <span class="option-label">置信度阈值</span>
          <el-slider v-model="confidence" :min="0.1" :max="1" :step="0.05" :format-tooltip="(v:number) => v.toFixed(2)" style="flex:1;" />
          <span class="option-value">{{ confidence.toFixed(2) }}</span>
        </div>
      </div>
      <div class="action-row">
        <el-button type="primary" size="large" :loading="detecting" :disabled="rawFiles.length === 0" @click="startBatch">
          <el-icon><Aim /></el-icon> 开始批量检测 ({{ rawFiles.length }} 张)
        </el-button>
        <el-button v-if="batchResults" size="large" @click="resetUpload">
          <el-icon><RefreshRight /></el-icon> 重新上传
        </el-button>
      </div>
    </el-card>

    <div v-if="detecting" class="progress-card slide-up stagger-2">
      <el-card>
        <div class="progress-info">
          <span>正在检测... {{ processedCount }} / {{ totalCount }}</span>
          <el-progress :percentage="totalCount > 0 ? Math.round(processedCount / totalCount * 100) : 0" :stroke-width="8" />
        </div>
      </el-card>
    </div>

    <div v-if="batchResults" class="results-section slide-up stagger-3">
      <el-card>
        <template #header>
          <div class="card-header-row">
            <span class="card-title">批量检测结果</span>
            <el-button v-if="batchResults.zipPath" type="success" @click="downloadZip">
              <el-icon><Download /></el-icon> 下载结果ZIP
            </el-button>
          </div>
        </template>
        <div class="results-grid">
          <div v-for="(item, idx) in batchResults.results" :key="idx" class="result-card-item">
            <div class="result-thumb">
              <img v-if="item.resultImage" :src="item.resultImage" alt="结果" />
              <div v-else class="error-thumb">
                <el-icon :size="24" color="#ef4444"><WarningFilled /></el-icon>
              </div>
            </div>
            <div class="result-detail">
              <span class="result-name truncate">{{ item.filename }}</span>
              <span v-if="item.objectCount !== undefined" class="result-stat">
                {{ item.objectCount }} 目标 · {{ item.inferenceTime }}ms
              </span>
              <span v-else class="result-error">{{ item.error }}</span>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { detectionApi } from '@/api/detection'
import { taskApi } from '@/api/task'
import type { UploadFile } from 'element-plus'

const uploadRef = ref()
const fileList = ref<UploadFile[]>([])
const rawFiles = ref<File[]>([])
const confidence = ref(0.25)
const detecting = ref(false)
const processedCount = ref(0)
const totalCount = ref(0)
const batchResults = ref<any>(null)
let pollTimer: ReturnType<typeof setInterval> | null = null

function handleChange(file: UploadFile, list: UploadFile[]) {
  fileList.value = list
  rawFiles.value = list.filter(f => f.raw).map(f => f.raw!) as File[]
}

function handleRemove(file: UploadFile, list: UploadFile[]) {
  fileList.value = list
  rawFiles.value = list.filter(f => f.raw).map(f => f.raw!) as File[]
}

function resetUpload() {
  fileList.value = []
  rawFiles.value = []
  batchResults.value = null
  processedCount.value = 0
  totalCount.value = 0
  uploadRef.value?.clearFiles()
}

function stopPoll() {
  if (pollTimer !== null) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

async function startBatch() {
  if (rawFiles.value.length === 0) return
  detecting.value = true
  processedCount.value = 0
  totalCount.value = rawFiles.value.length
  batchResults.value = null
  stopPoll()

  try {
    const formData = new FormData()
    rawFiles.value.forEach(f => formData.append('images', f))
    formData.append('confidence', confidence.value.toString())

    // 提交任务 — 后端始终走 Celery，立即返回 taskId
    const res: any = await detectionApi.detectBatch(formData)
    if (res.code !== 200) {
      ElMessage.error(res.message || '提交批量检测失败')
      detecting.value = false
      return
    }

    const taskId: number = res.data.taskId
    ElMessage.info('批量检测任务已进入队列，正在处理...')

    // 轮询任务状态
    pollTimer = setInterval(async () => {
      try {
        const statusRes: any = await taskApi.getTaskStatus(taskId)
        if (statusRes.code !== 200) return
        const { status, processedFiles, totalFiles } = statusRes.data
        processedCount.value = processedFiles ?? 0
        totalCount.value = totalFiles ?? totalCount.value

        if (status === 'completed') {
          stopPoll()
          // 获取任务详情（含所有检测结果）
          const detailRes: any = await taskApi.getTask(taskId)
          if (detailRes.code === 200) {
            const task = detailRes.data
            batchResults.value = {
              totalFiles: task.totalFiles,
              zipPath: task.resultZipPath,
              results: (task.results || []).map((r: any) => ({
                filename: r.originalImage ? r.originalImage.split('/').pop() : '未知文件',
                objectCount: r.objectCount,
                inferenceTime: r.inferenceTime,
                resultImage: r.resultImage,
              })),
            }
            ElMessage.success(`批量检测完成，共处理 ${task.totalFiles} 张图片`)
          }
          detecting.value = false
        } else if (status === 'failed') {
          stopPoll()
          ElMessage.error('批量检测任务失败，请重试')
          detecting.value = false
        }
      } catch {
        // 轮询网络异常暂不中断，继续等待
      }
    }, 2000)
  } catch {
    ElMessage.error('批量检测请求失败')
    detecting.value = false
    stopPoll()
  }
}

async function downloadZip() {
  if (!batchResults.value?.zipPath) return
  const path = batchResults.value.zipPath.replace(/^\/results\//, '')
  try {
    const res = await detectionApi.downloadFile(path)
    const blob = new Blob([res as any])
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = path.split('/').pop() || 'results.zip'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  } catch {
    ElMessage.error('下载失败')
  }
}

onUnmounted(() => stopPoll())
</script>

<style scoped lang="scss">
.card-title { font-family: var(--font-heading); font-size: var(--text-lg); font-weight: 600; }
.card-header-row { display: flex; justify-content: space-between; align-items: center; }

.batch-uploader {
  :deep(.el-upload-dragger) {
    width: 100%; border-radius: var(--radius-lg); border: 2px dashed var(--neutral-300);
    padding: var(--spacing-6);
    &:hover { border-color: var(--color-secondary); background: rgba(6,182,212,0.04); }
  }
  .upload-placeholder { text-align: center; em { color: var(--color-secondary); font-style: normal; } }
  .upload-hint { font-size: var(--text-xs); color: var(--neutral-400); margin-top: var(--spacing-1); }
}

.detect-options {
  margin: var(--spacing-4) 0;
  .option-row { display: flex; align-items: center; gap: var(--spacing-3); }
  .option-label { font-size: var(--text-sm); color: var(--neutral-600); white-space: nowrap; font-weight: 500; }
  .option-value { font-family: var(--font-mono); font-size: var(--text-sm); color: var(--color-secondary); font-weight: 600; }
}

.action-row { display: flex; justify-content: center; gap: var(--spacing-3); }

.progress-card { margin-top: var(--spacing-4); }
.progress-info { display: flex; flex-direction: column; gap: var(--spacing-2); }

.results-section { margin-top: var(--spacing-4); }

.results-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: var(--spacing-4);
}

.result-card-item {
  border: 1px solid var(--neutral-200); border-radius: var(--radius-lg); overflow: hidden;
  transition: all var(--duration-fast) ease;
  &:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }

  .result-thumb {
    height: 140px; background: var(--neutral-100); display: flex; align-items: center; justify-content: center;
    img { width: 100%; height: 100%; object-fit: cover; }
    .error-thumb { display: flex; align-items: center; justify-content: center; }
  }

  .result-detail {
    padding: var(--spacing-3); display: flex; flex-direction: column; gap: 2px;
    .result-name { font-size: var(--text-sm); font-weight: 500; color: var(--neutral-800); }
    .result-stat { font-size: var(--text-xs); color: var(--neutral-500); }
    .result-error { font-size: var(--text-xs); color: var(--color-error); }
  }
}
</style>
