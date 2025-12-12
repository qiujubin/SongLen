import { defineStore } from 'pinia'
import api from '../api'

export const usePlaylistStore = defineStore('playlist', {
  state: () => ({
    playlists: [],
    currentPlaylistId: null,
  }),
  actions: {
    async fetchPlaylists() {
      const response = await api.get('/playlists')
      this.playlists = response.data
    },
    async createPlaylist(name) {
      await api.post('/playlists', { name })
      await this.fetchPlaylists()
    },
    async deletePlaylist(id) {
        await api.delete(`/playlists/${id}`)
        await this.fetchPlaylists()
    }
  },
  getters: {
    defaultPlaylist: (state) => state.playlists.find(p => p.is_default)
  }
})
