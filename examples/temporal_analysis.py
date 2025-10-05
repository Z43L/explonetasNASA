class TemporalAnalyzer:
    """Análisis de tendencias temporales en descubrimientos de exoplanetas"""
    
    async def analyze_discovery_trends(self, start_year: int, end_year: int):
        """
        Analiza tendencias en los descubrimientos de exoplanetas
        a lo largo del tiempo.
        """
        trends_analysis = {}
        
        for year in range(start_year, end_year + 1):
            # Obtener planetas descubiertos en el año
            yearly_planets = await self.vector_db.get_planets_by_year(year)
            
            if yearly_planets:
                vectors = [p['vector'] for p in yearly_planets]
                
                # Análisis de clustering por año
                yearly_clusters = await self.detective.perform_comprehensive_clustering(vectors)
                
                trends_analysis[year] = {
                    "total_discoveries": len(yearly_planets),
                    "cluster_evolution": yearly_clusters,
                    "average_properties": self._calculate_yearly_averages(yearly_planets),
                    "discovery_methods": self._analyze_discovery_methods(yearly_planets)
                }
        
        return self._identify_temporal_patterns(trends_analysis)