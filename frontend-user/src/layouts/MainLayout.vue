<template>
  <div class="app-layout">
    <aside class="app-sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-logo">
        <el-icon :size="28" color="#818cf8"><Aim /></el-icon>
        <transition name="fade">
          <span v-if="!sidebarCollapsed" class="logo-text">YOLOv13</span>
        </transition>
      </div>
      <el-menu
        :default-active="activeRoute"
        :collapse="sidebarCollapsed"
        router
        class="sidebar-menu"
        background-color="transparent"
        text-color="rgba(255,255,255,0.7)"
        active-text-color="#818cf8"
      >
        <el-menu-item index="/">
          <el-icon><DataAnalysis /></el-icon>
          <template #title>工作台</template>
        </el-menu-item>
        <el-sub-menu index="detect">
          <template #title>
            <el-icon><Camera /></el-icon>
            <span>目标检测</span>
          </template>
          <el-menu-item index="/detect/single">单图检测</el-menu-item>
          <el-menu-item index="/detect/batch">批量检测</el-menu-item>
          <el-menu-item index="/detect/video">视频检测</el-menu-item>
        </el-sub-menu>
        <el-menu-item index="/tasks">
          <el-icon><List /></el-icon>
          <template #title>任务管理</template>
        </el-menu-item>
        <el-menu-item v-if="authStore.isAdmin" index="/models">
          <el-icon><Cpu /></el-icon>
          <template #title>模型管理</template>
        </el-menu-item>
        <el-menu-item v-if="authStore.isAdmin" index="/users">
          <el-icon><User /></el-icon>
          <template #title>用户管理</template>
        </el-menu-item>
      </el-menu>
      <div class="sidebar-footer">
        <el-button
          :icon="sidebarCollapsed ? Expand : Fold"
          text
          @click="sidebarCollapsed = !sidebarCollapsed"
          class="collapse-btn"
        />
      </div>
    </aside>

    <div class="app-main" :class="{ expanded: sidebarCollapsed }">
      <header class="app-header">
        <div class="header-left">
          <h2 class="page-title">{{ currentTitle }}</h2>
        </div>
        <div class="header-right">
          <el-dropdown trigger="click" @command="handleCommand">
            <div class="user-avatar">
              <el-avatar :size="36" class="avatar-circle">
                {{ authStore.username?.charAt(0)?.toUpperCase() }}
              </el-avatar>
              <span class="user-name">{{ authStore.userInfo?.nickname || authStore.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>个人中心
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <main class="app-content">
        <router-view v-slot="{ Component }">
          <transition name="content-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { Expand, Fold } from '@element-plus/icons-vue'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const sidebarCollapsed = ref(false)

const activeRoute = computed(() => route.path)
const currentTitle = computed(() => (route.meta.title as string) || '工作台')

function handleCommand(cmd: string) {
  if (cmd === 'profile') {
    router.push('/profile')
  } else if (cmd === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }).then(() => {
      authStore.logout()
      router.push('/login')
    }).catch(() => {})
  }
}
</script>

<style scoped lang="scss">
.app-layout {
  display: flex;
  min-height: 100vh;
}

.app-sidebar {
  width: var(--sidebar-width);
  background: var(--bg-sidebar);
  display: flex;
  flex-direction: column;
  transition: width var(--duration-normal) var(--ease-out);
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: 100;
  overflow: hidden;

  &.collapsed {
    width: var(--sidebar-collapsed);
  }
}

.sidebar-logo {
  height: var(--header-height);
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  padding: 0 var(--spacing-5);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);

  .logo-text {
    font-family: var(--font-heading);
    font-size: var(--text-xl);
    font-weight: 700;
    color: #fff;
    white-space: nowrap;
    letter-spacing: -0.5px;
  }
}

.sidebar-menu {
  flex: 1;
  border-right: none;
  padding: var(--spacing-2) var(--spacing-2);

  :deep(.el-menu-item),
  :deep(.el-sub-menu__title) {
    border-radius: var(--radius-md);
    margin-bottom: 2px;
    transition: all var(--duration-fast) ease;

    &:hover {
      background: rgba(255, 255, 255, 0.08);
    }

    &.is-active {
      background: rgba(129, 140, 248, 0.15);
      color: #818cf8;
    }
  }
}

.sidebar-footer {
  padding: var(--spacing-3);
  border-top: 1px solid rgba(255, 255, 255, 0.08);

  .collapse-btn {
    width: 100%;
    color: rgba(255, 255, 255, 0.6);

    &:hover {
      color: #fff;
    }
  }
}

.app-main {
  flex: 1;
  margin-left: var(--sidebar-width);
  transition: margin-left var(--duration-normal) var(--ease-out);
  display: flex;
  flex-direction: column;
  min-height: 100vh;

  &.expanded {
    margin-left: var(--sidebar-collapsed);
  }
}

.app-header {
  height: var(--header-height);
  background: var(--bg-header);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--neutral-200);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--spacing-6);
  position: sticky;
  top: 0;
  z-index: 50;
}

.page-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--neutral-900);
}

.header-right {
  display: flex;
  align-items: center;
  gap: var(--spacing-4);
}

.user-avatar {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  cursor: pointer;
  padding: var(--spacing-1) var(--spacing-2);
  border-radius: var(--radius-md);
  transition: background var(--duration-fast) ease;

  &:hover {
    background: var(--neutral-100);
  }

  .avatar-circle {
    background: linear-gradient(135deg, var(--color-primary), var(--color-secondary));
    color: #fff;
    font-weight: 600;
  }

  .user-name {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--neutral-700);
  }
}

.app-content {
  flex: 1;
  padding: var(--spacing-6);
  max-width: var(--content-max-width);
  width: 100%;
}

.content-fade-enter-active,
.content-fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.content-fade-enter-from {
  opacity: 0;
  transform: translateY(12px);
}
.content-fade-leave-to {
  opacity: 0;
}

.fade-enter-active, .fade-leave-active {
  transition: opacity var(--duration-fast) ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
</style>
