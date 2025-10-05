class HabitabilityStudy:
    """Estudio estadístico de condiciones de habitabilidad"""
    
    async def analyze_habitability_factors(self, sample_size: int = 1000):
        """
        Analiza factores que influyen en la habitabilidad planetaria
        usando técnicas estadísticas avanzadas.
        """
        # Obtener muestra representativa
        sample_vectors = await self.vector_db.get_random_sample(sample_size)
        
        # Calcular índices de habitabilidad
        habitability_analysis = await self._calculate_habitability_indices(sample_vectors)
        
        # Análisis de correlación
        correlation_analysis = self._analyze_habitability_correlations(habitability_analysis)
        
        # Identificación de factores clave
        key_factors = self._identify_key_habitability_factors(correlation_analysis)
        
        return {
            "habitability_distribution": habitability_analysis,
            "correlation_analysis": correlation_analysis,
            "key_factors": key_factors,
            "statistical_significance": self._calculate_statistical_significance(correlation_analysis)
        }