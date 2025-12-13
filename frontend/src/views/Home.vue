<template>
  <div class="home">
    <div class="header">
      <div class="title-section">
        <h2 class="page-title">{{ currentPlaylistName }}</h2>
        <span class="score-count">{{ scores.length }} 首简谱</span>
      </div>
      <div class="actions">
        <el-select v-model="sortOrder" placeholder="排序方式" size="large" style="width: 150px; margin-right: 12px;">
           <el-option label="按热度排序" value="view_count_desc" />
           <el-option label="最新创建" value="created_at_desc" />
           <el-option label="最早创建" value="created_at_asc" />
           <el-option label="最近修改" value="updated_at_desc" />
        </el-select>
        <el-button type="primary" size="large" @click="$router.push({ path: '/score/create', query: { playlistId: playlistId } })">
          <el-icon><Plus /></el-icon> 添加简谱
        </el-button>
        <el-button v-if="currentPlaylist && !currentPlaylist.is_default" type="danger" plain size="large" @click="confirmDeletePlaylist">
          <el-icon><Delete /></el-icon> 删除歌单
        </el-button>
      </div>
    </div>
    
    <el-empty v-if="scores.length === 0" description="暂无简谱，快去添加吧！" :image-size="200" />
    
    <div class="score-grid" v-else>
      <div 
        v-for="score in sortedScores" 
        :key="score.id" 
        class="score-card-wrapper"
        @click="$router.push(`/score/${score.id}`)"
      >
        <el-card class="score-card" :body-style="{ padding: '0px' }" shadow="hover">
          <div class="image-container">
              <img v-if="score.cover_path" :src="getImageUrl(score.cover_path)" class="image"/>
              <div v-else class="image-placeholder">
                  <el-icon :size="48"><Picture /></el-icon>
              </div>
              <div class="hover-overlay">
                <el-button type="primary" circle @click.stop="$router.push(`/score/edit/${score.id}`)"><el-icon><Edit /></el-icon></el-button>
                <el-popconfirm title="确定删除这首简谱吗？" @confirm="deleteScore(score.id)" confirm-button-text="删除" cancel-button-text="取消">
                    <template #reference>
                        <el-button type="danger" circle @click.stop><el-icon><Delete /></el-icon></el-button>
                    </template>
                </el-popconfirm>
              </div>
          </div>
          <div class="card-content">
            <h3 class="title" :title="score.title">{{ score.title }}</h3>
            <div class="meta">
               <span class="view-count"><el-icon><View /></el-icon> {{ score.view_count }} 次练习</span>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePlaylistStore } from '../stores/playlist'
import api from '../api'
import { View, Edit, Delete, Picture, Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const playlistStore = usePlaylistStore()

const scores = ref([])
const sortOrder = ref('created_at_desc')
const playlistId = computed(() => route.params.id)

const currentPlaylist = computed(() => {
    if (!playlistId.value) return null
    return playlistStore.playlists.find(p => p.id == playlistId.value)
})

const sortedScores = computed(() => {
    const list = [...scores.value]
    switch (sortOrder.value) {
        case 'view_count_desc':
            return list.sort((a, b) => (b.view_count || 0) - (a.view_count || 0))
        case 'created_at_desc':
            return list.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
        case 'created_at_asc':
            return list.sort((a, b) => new Date(a.created_at) - new Date(b.created_at))
        case 'updated_at_desc':
            return list.sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
        default:
            return list
    }
})

const currentPlaylistName = computed(() => currentPlaylist.value ? currentPlaylist.value.name : '所有简谱')

const getImageUrl = (path) => {
    if (!path) return ''
    return `${api.defaults.baseURL}/static/${path}`
}

const fetchScores = async () => {
    if (!playlistId.value) return
    try {
        const response = await api.get(`/scores/playlist/${playlistId.value}`)
        scores.value = response.data
    } catch (error) {
        console.error(error)
    }
}

const deleteScore = async (id) => {
    try {
        await api.delete(`/scores/${id}`)
        ElMessage.success('简谱已删除')
        fetchScores()
    } catch (error) {
        ElMessage.error('删除失败')
    }
}

const confirmDeletePlaylist = () => {
    ElMessageBox.confirm(
        '删除歌单后，其下的简谱将自动移动到默认歌单。是否继续？',
        '删除确认',
        {
            confirmButtonText: '确认删除',
            cancelButtonText: '取消',
            type: 'warning',
        }
    ).then(async () => {
        try {
            await playlistStore.deletePlaylist(playlistId.value)
            ElMessage.success('歌单已删除')
            // Redirect to default playlist
            const defaultPl = playlistStore.defaultPlaylist
            if (defaultPl) {
                router.push(`/playlists/${defaultPl.id}`)
            } else {
                router.push('/')
            }
        } catch (error) {
            ElMessage.error('删除失败')
        }
    })
}

watch(playlistId, () => {
    fetchScores()
}, { immediate: true })

</script>

<style scoped>
.home {
    padding: 30px 40px;
    max-width: 1600px;
    margin: 0 auto;
}
.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 30px;
}
.title-section {
  display: flex;
  align-items: baseline;
  gap: 15px;
}
.page-title {
  font-size: 28px;
  color: #1a1a1a;
  margin: 0;
  font-weight: 600;
}
.score-count {
  color: #909399;
  font-size: 14px;
}
.actions {
  display: flex;
  align-items: center;
}
.score-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 25px;
}
.score-card {
    border: none;
    border-radius: 12px;
    transition: all 0.3s ease;
    overflow: hidden;
    height: 100%;
}
.score-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 20px rgba(0,0,0,0.08);
}
.image-container {
    width: 100%;
    aspect-ratio: 1;
    background-color: #f5f7fa;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    position: relative;
}
.image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.3s ease;
}
.score-card:hover .image {
    transform: scale(1.05);
}
.image-placeholder {
    color: #c0c4cc;
}
.hover-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 15px;
  opacity: 0;
  transition: opacity 0.3s ease;
}
.score-card:hover .hover-overlay {
  opacity: 1;
}
.card-content {
    padding: 16px;
    background: #fff;
}
.title {
    margin: 0 0 8px;
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.meta {
    color: #909399;
    font-size: 13px;
    display: flex;
    align-items: center;
}
.view-count {
    display: flex;
    align-items: center;
    gap: 6px;
}
</style>
