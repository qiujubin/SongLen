<template>
  <div class="home">
    <div class="header">
      <h2>{{ currentPlaylistName }}</h2>
      <div class="actions">
        <el-button type="primary" @click="$router.push({ path: '/score/create', query: { playlistId: playlistId } })">Add Score</el-button>
        <el-button v-if="currentPlaylist && !currentPlaylist.is_default" type="danger" @click="confirmDeletePlaylist">Delete Playlist</el-button>
      </div>
    </div>
    
    <el-empty v-if="scores.length === 0" description="No scores found" />
    
    <div class="score-grid" v-else>
      <el-card 
        v-for="score in scores" 
        :key="score.id" 
        class="score-card" 
        :body-style="{ padding: '0px' }" 
        shadow="hover" 
        @click="$router.push(`/score/${score.id}`)"
      >
        <div class="image-container">
            <img v-if="score.cover_path" :src="getImageUrl(score.cover_path)" class="image"/>
            <div v-else class="image-placeholder">
                <el-icon :size="40"><Picture /></el-icon>
            </div>
        </div>
        <div class="card-content">
          <h3 class="title" :title="score.title">{{ score.title }}</h3>
          <div class="meta">
             <span class="view-count"><el-icon><View /></el-icon> {{ score.view_count }}</span>
          </div>
          <div class="hover-actions" @click.stop>
             <el-button type="primary" size="small" circle @click="$router.push(`/score/edit/${score.id}`)"><el-icon><Edit /></el-icon></el-button>
             <el-popconfirm title="Delete this score?" @confirm="deleteScore(score.id)">
                <template #reference>
                    <el-button type="danger" size="small" circle><el-icon><Delete /></el-icon></el-button>
                </template>
             </el-popconfirm>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePlaylistStore } from '../stores/playlist'
import api from '../api'
import { View, Edit, Delete, Picture } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const playlistStore = usePlaylistStore()

const scores = ref([])
const playlistId = computed(() => route.params.id)

const currentPlaylist = computed(() => {
    if (!playlistId.value) return null
    return playlistStore.playlists.find(p => p.id == playlistId.value)
})

const currentPlaylistName = computed(() => currentPlaylist.value ? currentPlaylist.value.name : 'All Scores')

const getImageUrl = (path) => {
    if (!path) return ''
    return `http://localhost:8000/static/${path}`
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
        ElMessage.success('Score deleted')
        fetchScores()
    } catch (error) {
        ElMessage.error('Failed to delete score')
    }
}

const confirmDeletePlaylist = () => {
    ElMessageBox.confirm(
        'This will move all scores to the default playlist. Continue?',
        'Warning',
        {
            confirmButtonText: 'Delete',
            cancelButtonText: 'Cancel',
            type: 'warning',
        }
    ).then(async () => {
        try {
            await playlistStore.deletePlaylist(playlistId.value)
            ElMessage.success('Playlist deleted')
            // Redirect to default playlist
            const defaultPl = playlistStore.defaultPlaylist
            if (defaultPl) {
                router.push(`/playlists/${defaultPl.id}`)
            } else {
                router.push('/')
            }
        } catch (error) {
            ElMessage.error('Failed to delete playlist')
        }
    })
}

watch(playlistId, () => {
    fetchScores()
}, { immediate: true })

</script>

<style scoped>
.home {
    padding: 20px;
}
.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}
.score-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 20px;
}
.score-card {
    cursor: pointer;
    position: relative;
    transition: transform 0.2s;
}
.score-card:hover {
    transform: translateY(-5px);
}
.image-container {
    width: 100%;
    height: 150px;
    background-color: #f0f2f5;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}
.image {
    width: 100%;
    height: 100%;
    object-fit: cover;
}
.image-placeholder {
    color: #909399;
}
.card-content {
    padding: 14px;
}
.title {
    margin: 0 0 10px;
    font-size: 16px;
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
    gap: 4px;
}
.hover-actions {
    position: absolute;
    top: 10px;
    right: 10px;
    display: none;
}
.score-card:hover .hover-actions {
    display: flex;
    gap: 5px;
}
</style>
