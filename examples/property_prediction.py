class PropertyPredictor:
    """Sistema de predicción de propiedades planetarias"""
    
    async def predict_missing_properties(self, planet_name: str, 
                                       missing_properties: List[str]):
        """
        Predice propiedades faltantes de un exoplaneta basándose
        en planetas similares con datos completos.
        """
        # Obtener vector del planeta con propiedades faltantes
        planet_vector = await self._get_planet_vector(planet_name)
        
        # Encontrar los vecinos más similares con datos completos
        similar_planets = await self.detective.find_similar_planets(
            query_vector=planet_vector,
            filters={"data_completeness": {"$gte": 0.9}},
            top_k=10
        )
        
        # Predecir propiedades faltantes usando promedios ponderados por similitud
        predictions = {}
        for property_name in missing_properties:
            weighted_sum = 0
            similarity_sum = 0
            
            for planet in similar_planets:
                if property_name in planet['metadata']:
                    weight = planet['similarity_score']
                    weighted_sum += planet['metadata'][property_name] * weight
                    similarity_sum += weight
            
            if similarity_sum > 0:
                predictions[property_name] = weighted_sum / similarity_sum
        
        return {
            "planet": planet_name,
            "predictions": predictions,
            "confidence": self._calculate_prediction_confidence(similar_planets),
            "similar_planets_used": [p['planet_name'] for p in similar_planets]
        }