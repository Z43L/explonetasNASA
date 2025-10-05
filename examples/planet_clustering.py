class PlanetClustering:
    """Sistema de clustering automático para descubrir familias planetarias"""
    
    async def discover_planet_families(self, clustering_method: str = "hdbscan"):
        """
        Descubre agrupaciones naturales en el espacio de características
        que puedan representar nuevas categorías planetarias.
        """
        # Obtener todos los vectores planetarios
        all_vectors = await self.vector_db.get_all_vectors()
        
        # Aplicar clustering avanzado
        cluster_analysis = await self.detective.perform_comprehensive_clustering(
            vectors=all_vectors,
            method=clustering_method
        )
        
        # Analizar características distintivas de cada cluster
        family_profiles = self._analyze_cluster_characteristics(cluster_analysis)
        
        return {
            "clusters": cluster_analysis,
            "family_profiles": family_profiles,
            "scientific_insights": self._generate_clustering_insights(family_profiles)
        }