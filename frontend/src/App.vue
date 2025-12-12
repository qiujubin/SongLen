<template>
  <el-container class="layout-container">
    <el-aside width="250px" class="aside">
      <div class="logo">Songlen 🎼</div>
      <el-menu :default-active="activeMenu" router class="el-menu-vertical">
        <el-menu-item v-for="p in playlistStore.playlists" :key="p.id" :index="`/playlists/${p.id}`">
          <el-icon><List /></el-icon>
          <span>{{ p.name }}</span>
        </el-menu-item>
        <div class="add-playlist-btn" @click="showAddDialog = true">
          <el-button type="primary" link><el-icon><Plus /></el-icon> New Playlist</el-button>
        </div>
      </el-menu>
    </el-aside>
    <el-main>
      <router-view :key="$route.fullPath" />
    </el-main>
  </el-container>

  <el-dialog v-model="showAddDialog" title="New Playlist" width="30%">
    <el-input v-model="newPlaylistName" placeholder="Enter playlist name" @keyup.enter="createPlaylist" />
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="showAddDialog = false">Cancel</el-button>
        <el-button type="primary" @click="createPlaylist">Create</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { usePlaylistStore } from './stores/playlist'
import { List, Plus } from '@element-plus/icons-vue'

const playlistStore = usePlaylistStore()
const route = useRoute()
const showAddDialog = ref(false)
const newPlaylistName = ref('')

const activeMenu = computed(() => route.path)

onMounted(async () => {
  await playlistStore.fetchPlaylists()
})

const createPlaylist = async () => {
  if (newPlaylistName.value.trim()) {
    await playlistStore.createPlaylist(newPlaylistName.value)
    newPlaylistName.value = ''
    showAddDialog.value = false
  }
}
</script>

<style>
html, body, #app {
  height: 100%;
  margin: 0;
  padding: 0;
}
.layout-container {
  height: 100vh;
}
.aside {
  background-color: #f5f7fa;
  border-right: 1px solid #e6e6e6;
  display: flex;
  flex-direction: column;
}
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
  border-bottom: 1px solid #e6e6e6;
}
.el-menu-vertical {
  border-right: none;
  flex: 1;
}
.add-playlist-btn {
  padding: 10px;
  text-align: center;
  cursor: pointer;
  border-top: 1px solid #e6e6e6;
}
</style>
