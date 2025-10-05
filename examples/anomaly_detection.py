class AnomalyDetection:
    """Sistema de detección de anomalías para descubrimiento científico"""
    
    async def find_exceptional_planets(self, anomaly_threshold: float = 0.95):
        """
        Identifica planetas con características extraordinarias
        que merecen investigación adicional.
        """
        vectors = await self.vector_db.get_all_vectors()
        
        anomalous_planets = await self.detective.detect_anomalous_planets(
            vectors=vectors,
            threshold=anomaly_threshold
        )
        
        # Analizar el contexto científico de las anomalías
        scientific_analysis = await self._analyze_anomaly_context(anomalous_planets)
        
        return {
            "anomalous_planets": anomalous_planets,
            "scientific_significance": scientific_analysis,
            "follow_up_recommendations": self._generate_follow_up_recommendations(anomalous_planets)
        }