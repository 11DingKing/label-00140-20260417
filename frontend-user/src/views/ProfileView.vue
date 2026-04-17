<template>
  <div class="profile-view">
    <div class="profile-grid">
      <el-card class="slide-up">
        <template #header><span class="card-title">个人信息</span></template>
        <el-form :model="profileForm" label-width="80px">
          <el-form-item label="用户名">
            <el-input :model-value="authStore.userInfo?.username" disabled />
          </el-form-item>
          <el-form-item label="角色">
            <el-tag :type="authStore.isAdmin ? 'danger' : ''">{{ authStore.isAdmin ? '管理员' : '普通用户' }}</el-tag>
          </el-form-item>
          <el-form-item label="昵称">
            <el-input v-model="profileForm.nickname" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="profileForm.email" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="saving" @click="saveProfile">保存修改</el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <el-card class="slide-up stagger-2">
        <template #header><span class="card-title">修改密码</span></template>
        <el-form :model="pwdForm" label-width="80px">
          <el-form-item label="原密码">
            <el-input v-model="pwdForm.oldPassword" type="password" show-password />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input v-model="pwdForm.newPassword" type="password" show-password />
          </el-form-item>
          <el-form-item label="确认密码">
            <el-input v-model="pwdForm.confirmPassword" type="password" show-password />
          </el-form-item>
          <el-form-item>
            <el-button type="warning" :loading="changingPwd" @click="changePassword">修改密码</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/api/auth'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const saving = ref(false)
const changingPwd = ref(false)
const profileForm = reactive({ nickname: '', email: '' })
const pwdForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

onMounted(() => {
  profileForm.nickname = authStore.userInfo?.nickname || ''
  profileForm.email = authStore.userInfo?.email || ''
})

async function saveProfile() {
  saving.value = true
  try {
    const res: any = await authApi.updateProfile({ nickname: profileForm.nickname, email: profileForm.email })
    if (res.code === 200) {
      ElMessage.success('信息更新成功')
      await authStore.fetchProfile()
    } else ElMessage.error(res.message)
  } finally { saving.value = false }
}

async function changePassword() {
  if (!pwdForm.oldPassword || !pwdForm.newPassword) {
    ElMessage.warning('请填写完整'); return
  }
  if (pwdForm.newPassword !== pwdForm.confirmPassword) {
    ElMessage.warning('两次输入的密码不一致'); return
  }
  if (pwdForm.newPassword.length < 6) {
    ElMessage.warning('密码长度至少6位'); return
  }
  changingPwd.value = true
  try {
    const res: any = await authApi.changePassword({ oldPassword: pwdForm.oldPassword, newPassword: pwdForm.newPassword })
    if (res.code === 200) {
      ElMessage.success('密码修改成功')
      Object.assign(pwdForm, { oldPassword: '', newPassword: '', confirmPassword: '' })
    } else ElMessage.error(res.message)
  } finally { changingPwd.value = false }
}
</script>

<style scoped lang="scss">
.profile-grid { display: grid; grid-template-columns: 1fr 1fr; gap: var(--spacing-6); }
.card-title { font-family: var(--font-heading); font-size: var(--text-lg); font-weight: 600; }
</style>
