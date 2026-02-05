<template>
  <el-container class="layout-container">
    <el-aside width="260px" class="aside">
      <div class="logo">
        <span class="logo-icon">🎹</span>
        <span class="logo-text">SongLen 乐谱</span>
      </div>
      <div class="menu-container">
        <el-menu :default-active="activeMenu" router class="el-menu-vertical" :border="false">
          <el-menu-item v-for="p in playlistStore.playlists" :key="p.id" :index="`/playlists/${p.id}`">
            <el-icon><List /></el-icon>
            <span class="menu-text">{{ p.name }}</span>
          </el-menu-item>
        </el-menu>
      </div>
      <div class="add-playlist-btn" @click="showAddDialog = true">
        <el-button type="primary" plain class="full-width-btn">
          <el-icon><Plus /></el-icon> 新建歌单
        </el-button>
      </div>
    </el-aside>
    <el-main class="main-content">
      <router-view :key="$route.fullPath" />
    </el-main>
  </el-container>

  <el-dialog v-model="showAddDialog" title="新建歌单" width="400px" center destroy-on-close>
    <el-input
      v-model="newPlaylistName"
      placeholder="请输入歌单名称"
      size="large"
      @keyup.enter="createPlaylist"
      prefix-icon="FolderAdd"
    />
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="showAddDialog = false">取 消</el-button>
        <el-button type="primary" @click="createPlaylist">创 建</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePlaylistStore } from './stores/playlist'
import { List, Plus, FolderAdd } from '@element-plus/icons-vue'

const playlistStore = usePlaylistStore()
const route = useRoute()
const router = useRouter()
const showAddDialog = ref(false)
const newPlaylistName = ref('')

const activeMenu = computed(() => route.path)

onMounted(async () => {
  await playlistStore.fetchPlaylists()

  // 如果当前在根路径且有默认播放列表，自动跳转
  if (route.path === '/') {
    const defaultPlaylist = playlistStore.defaultPlaylist
    if (defaultPlaylist) {
      router.replace(`/playlists/${defaultPlaylist.id}`)
    } else if (playlistStore.playlists.length > 0) {
      router.replace(`/playlists/${playlistStore.playlists[0].id}`)
    }
  }
})

const createPlaylist = async () => {
  if (newPlaylistName.value.trim()) {
    await playlistStore.createPlaylist(newPlaylistName.value)
    newPlaylistName.value = ''
    showAddDialog.value = false
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
  display: flex;
}
.aside {
  background-color: #ffffff;
  border-right: 1px solid #ebeef5;
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 8px rgba(0,0,0,0.02);
  z-index: 10;
}
.logo {
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid #f0f0f0;
}
.logo-icon {
  font-size: 28px;
}
.logo-text {
  font-size: 20px;
  font-weight: 700;
  color: #303133;
  letter-spacing: 1px;
}
.menu-container {
  flex: 1;
  overflow-y: auto;
  padding: 10px 0;
}
.el-menu-vertical {
  border-right: none;
}
:deep(.el-menu-item) {
  height: 50px;
  line-height: 50px;
  margin: 4px 12px;
  border-radius: 8px;
  color: #606266;
}
:deep(.el-menu-item.is-active) {
  background-color: var(--el-color-primary-light-9);
  color: var(--el-color-primary);
  font-weight: 600;
}
:deep(.el-menu-item:hover) {
  background-color: #f5f7fa;
}
.menu-text {
  margin-left: 8px;
  font-size: 15px;
}
.add-playlist-btn {
  padding: 20px;
  border-top: 1px solid #f0f0f0;
  background: #fff;
}
.full-width-btn {
  width: 100%;
  height: 40px;
  font-size: 15px;
}
.main-content {
  background-color: #f5f7fa;
  padding: 0;
}
</style>
