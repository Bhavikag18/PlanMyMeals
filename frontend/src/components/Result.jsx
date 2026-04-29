import React from 'react';

const Result = ({ data }) => {
  if (!data) return null;

  if (data.Error) {
    return (
      <div className="result-card" style={{ border: '2px solid #ef4444', backgroundColor: '#fef2f2' }}>
        <h2 style={{ color: '#b91c1c' }}>⚠️ Configuration Error</h2>
        <p style={{ color: '#991b1b', fontSize: '1.1rem' }}>{data.Error}</p>
      </div>
    );
  }

  return (
    <div className="result-card">
      <h2>Your Personalized Diet Plan</h2>
      {data.HealthCondition && data.HealthCondition !== "None" && (
        <div style={{
          backgroundColor: '#e0f2fe',
          color: '#0369a1',
          padding: '0.6rem',
          borderRadius: '0.5rem',
          marginBottom: '1rem',
          display: 'block',
          border: '1px solid #bae6fd'
        }}>
          <div style={{ fontWeight: 'bold' }}>🩺 {data.HealthCondition} Mode Active</div>
          {data.LLMDescription && (
            <div style={{ fontSize: '0.9rem', marginTop: '4px', fontStyle: 'italic' }}>
              {data.LLMDescription}
            </div>
          )}
        </div>
      )}
      <div className="stats-grid">
        <div className="stat-box">
          <div>BMR</div>
          <div className="stat-value">{data.BMR}</div>
          <div>kcal/day</div>
        </div>
        <div className="stat-box">
          <div>Target Calories</div>
          <div className="stat-value">{data.TargetCalories || data.TDEE}</div>
          <div>kcal/day</div>
        </div>
        <div className="stat-box">
          <div>Plan Total</div>
          <div className="stat-value">{data.TotalCalories}</div>
          <div>kcal/day</div>
        </div>

        {data.Accuracy !== undefined && (
          <div className="stat-box">
            <div>Accuracy</div>
            <div className="stat-value">{data.Accuracy}%</div>
            <div>Match</div>
          </div>
        )}
      </div>

      {/* Macro Breakdown Section */}
      {data.TargetMacros && (
        <div style={{ marginTop: '1rem', marginBottom: '1rem' }}>
          <h3>Macronutrients Breakdown</h3>
          <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>

            <div className="stat-box" style={{ backgroundColor: '#f0fdf4', borderColor: '#bbf7d0' }}>
              <div style={{ color: '#15803d', fontWeight: 'bold' }}>Protein</div>
              <div className="stat-value" style={{ color: '#15803d' }}>{data.TotalProtein}g</div>
              <div style={{ fontSize: '0.85rem', color: '#666' }}>Target: {data.TargetMacros.Protein}g</div>
            </div>

            <div className="stat-box" style={{ backgroundColor: '#fff7ed', borderColor: '#fed7aa' }}>
              <div style={{ color: '#c2410c', fontWeight: 'bold' }}>Carbs</div>
              <div className="stat-value" style={{ color: '#c2410c' }}>{data.TotalCarbs}g</div>
              <div style={{ fontSize: '0.85rem', color: '#666' }}>Target: {data.TargetMacros.Carbs}g</div>
            </div>

            <div className="stat-box" style={{ backgroundColor: '#fefce8', borderColor: '#fef08a' }}>
              <div style={{ color: '#a16207', fontWeight: 'bold' }}>Fats</div>
              <div className="stat-value" style={{ color: '#a16207' }}>{data.TotalFats}g</div>
              <div style={{ fontSize: '0.85rem', color: '#666' }}>Target: {data.TargetMacros.Fats}g</div>
            </div>

          </div>
        </div>
      )}

      <h3>Recommended Meals</h3>
      {Object.entries(data.Plan).map(([mealType, meal]) => (
        <div key={mealType} className="meal-item">
          <div className="meal-name">
            <strong>{mealType}:</strong> {meal ? meal.Name : 'No recommendation found'}
          </div>
          {meal && (
            <div className="meal-stats">
              {meal.Calories} kcal |
              <span style={{ color: '#15803d', fontWeight: 'bold' }}> P: {meal.Proteins}g</span> |
              <span style={{ color: '#a16207' }}> F: {meal.Fats}g</span> |
              <span style={{ color: '#c2410c' }}> C: {meal.Carbs}g</span>
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

export default Result;
