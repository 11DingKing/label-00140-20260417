<template>
  <div class="single-detection">
    <div class="detect-panel">
      <el-card class="upload-card slide-up">
        <template #header><span class="card-title">上传图片</span></template>
        <el-upload
          ref="uploadRef"
          class="image-uploader"
          drag
          :auto-upload="false"
          :limit="1"
          accept=".jpg,.jpeg,.png,.bmp,.webp,.tiff"
          :on-change="handleFileChange"
          :on-exceed="() => ElMessage.warning('仅支持上传一张图片')"
        >
          <div v-if="!previewUrl" class="upload-placeholder">
            <el-icon :size="48" color="#6366f1"><UploadFilled /></el-icon>
            <p class="upload-text">拖拽图片到此处，或<em>点击上传</em></p>
            <p class="upload-hint">支持 JPG / PNG / BMP / WebP / TIFF 格式</p>
          </div>
          <img v-else :src="previewUrl" class="preview-image" alt="预览" />
        </el-upload>
        <div class="detect-options">
          <div class="option-row">
            <span class="option-label">置信度阈值</span>
            <el-slider v-model="confidence" :min="0.1" :max="1" :step="0.05" :format-tooltip="(v:number) => v.toFixed(2)" style="flex:1;" />
            <span class="option-value">{{ confidence.toFixed(2) }}</span>
          </div>
        </div>
        <div class="btn-row">
          <el-button type="primary" size="large" :loading="detecting" :disabled="!selectedFile" class="detect-btn" @click="startDetection">
            <el-icon><Aim /></el-icon> 开始检测
          </el-button>
          <el-button v-if="result" size="large" class="detect-btn" @click="resetUpload">
            <el-icon><RefreshRight /></el-icon> 重新上传
          </el-button>
        </div>
      </el-card>

      <el-card v-if="result" class="result-card slide-up stagger-2">
        <template #header>
          <div class="card-header-row">
            <span class="card-title">检测结果</span>
            <el-tag type="success" round>{{ result.objectCount }} 个目标</el-tag>
          </div>
        </template>
        <div class="result-image-wrap">
          <img :src="result.resultImage" class="result-image" alt="检测结果" />
        </div>
        <div class="result-meta">
          <div class="meta-item">
            <span class="meta-label">推理耗时</span>
            <span class="meta-value">{{ result.inferenceTime }}ms</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">模型版本</span>
            <span class="meta-value">{{ result.modelVersion }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">图像尺寸</span>
            <span class="meta-value">{{ result.imageWidth }} × {{ result.imageHeight }}</span>
          </div>
        </div>
        <div v-if="result.detections && result.detections.length > 0" class="detection-list">
          <h4 class="list-title">检测详情</h4>
          <el-table :data="result.detections" stripe size="small" max-height="300">
            <el-table-column prop="className" label="类别" width="120" />
            <el-table-column label="置信度" width="100">
              <template #default="{ row }">
                <el-progress :percentage="Math.round(row.confidence * 100)" :stroke-width="6" :color="getConfColor(row.confidence)" />
              </template>
            </el-table-column>
            <el-table-column label="位置" min-width="200">
              <template #default="{ row }">
                <span class="font-mono" style="font-size:12px;">
                  [{{ row.bbox.map((v:number) => Math.round(v)).join(', ') }}]
                </span>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { detectionApi } from '@/api/detection'
import type { UploadFile } from 'element-plus'

const uploadRef = ref()
const selectedFile = ref<File | null>(null)
const previewUrl = ref('')
const confidence = ref(0.25)
const detecting = ref(false)
const result = ref<any>(null)

function handleFileChange(file: UploadFile) {
  if (file.raw) {
    selectedFile.value = file.raw
    previewUrl.value = URL.createObjectURL(file.raw)
    result.value = null
  }
}

function resetUpload() {
  selectedFile.value = null
  previewUrl.value = ''
  result.value = null
  uploadRef.value?.clearFiles()
}

function getConfColor(conf: number) {
  if (conf >= 0.8) return '#10b981'
  if (conf >= 0.5) return '#f59e0b'
  return '#ef4444'
}

async function startDetection() {
  if (!selectedFile.value) return
  detecting.value = true
  try {
    const formData = new FormData()
    formData.append('image', selectedFile.value)
    formData.append('confidence', confidence.value.toString())
    const res: any = await detectionApi.detectSingle(formData)
    if (res.code === 200) {
      result.value = res.data
      ElMessage.success(`检测完成，发现 ${res.data.objectCount} 个目标`)
    } else {
      ElMessage.error(res.message || '检测失败')
    }
  } catch (e: any) {
    ElMessage.error('检测请求失败')
  } finally {
    detecting.value = false
  }
}
</script>

<style scoped lang="scss">
.detect-panel {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-6);
  align-items: start;
}

.card-title {
  font-family: var(--font-heading);
  font-size: var(--text-lg);
  font-weight: 600;
}

.card-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.image-uploader {
  :deep(.el-upload-dragger) {
    width: 100%;
    border-radius: var(--radius-lg);
    border: 2px dashed var(--neutral-300);
    transition: all var(--duration-fast) ease;
    padding: var(--spacing-8) var(--spacing-4);

    &:hover {
      border-color: var(--color-primary);
      background: var(--color-primary-bg);
    }
  }
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-2);

  .upload-text {
    color: var(--neutral-600);
    em { color: var(--color-primary); font-style: normal; }
  }

  .upload-hint {
    font-size: var(--text-xs);
    color: var(--neutral-400);
  }
}

.preview-image {
  max-width: 100%;
  max-height: 300px;
  border-radius: var(--radius-md);
  object-fit: contain;
}

.detect-options {
  margin: var(--spacing-4) 0;

  .option-row {
    display: flex;
    align-items: center;
    gap: var(--spacing-3);
  }

  .option-label {
    font-size: var(--text-sm);
    color: var(--neutral-600);
    white-space: nowrap;
    font-weight: 500;
  }

  .option-value {
    font-family: var(--font-mono);
    font-size: var(--text-sm);
    color: var(--color-primary);
    font-weight: 600;
    min-width: 40px;
  }
}

.btn-row {
  display: flex;
  gap: var(--spacing-3);
}

.detect-btn {
  flex: 1;
  height: 48px;
  font-size: var(--text-base);
  font-weight: 600;
  border-radius: var(--radius-lg);
}

.result-image-wrap {
  text-align: center;
  margin-bottom: var(--spacing-4);

  .result-image {
    max-width: 100%;
    border-radius: var(--radius-md);
    box-shadow: var(--shadow-md);
  }
}

.result-meta {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--spacing-3);
  margin-bottom: var(--spacing-4);

  .meta-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--spacing-3);
    background: var(--neutral-50);
    border-radius: var(--radius-md);
  }

  .meta-label {
    font-size: var(--text-xs);
    color: var(--neutral-500);
  }

  .meta-value {
    font-family: var(--font-heading);
    font-weight: 600;
    color: var(--neutral-800);
    margin-top: 2px;
  }
}

.list-title {
  font-size: var(--text-sm);
  font-weight: 600;
  margin-bottom: var(--spacing-2);
  color: var(--neutral-700);
}
</style>
