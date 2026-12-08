import { useEffect, useState } from 'react'
import { recipeSuggestions } from '../api.js'
import RecipeDetail from './RecipeDetail.jsx'


export default function Recipes() {
  const [suggestions, setSuggestions] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const [reloadKey, setReloadKey] = useState(0)
  const [selectedId, setSelectedId] = useState(null)

  useEffect(() => {
    let active = true

    async function loadSuggestions() {
      setIsLoading(true)
      setError('')

      try {
        const results = await recipeSuggestions()
        if (active) {
          setSuggestions(results)
        }
      } catch (requestError) {
        if (active) {
          setError(requestError.message)
        }
      } finally {
        if (active) {
          setIsLoading(false)
        }
      }
    }

    loadSuggestions()
    return () => {
      active = false
    }
  }, [reloadKey])

  return (
    <section className="card" aria-labelledby="recipes-title">
      <div className = "recipes-header"> 
        <h2 id = "recipes-title"> Recipe Suggestions </h2>
        <button type ="button" onClick = {() => setReloadKey((key) => key + 1 )} disabled = {isLoading}> 
          Refresh
        </button>
      </div>
      {isLoading ? (
        <p role="status">Finding recipes for your pantry...</p>
      ) : error ? (
        <div>
          <p role="alert">{error}</p>
          <button type="button" onClick={() => setReloadKey((key) => key + 1)}>
            Try again
          </button>
        </div>
      ) : suggestions.length === 0 ? (
        <p className="empty">
          No recipe suggestions yet. Add ingredients to your pantry to get started.
        </p>
      ) : (
        <ul>
          {suggestions.map((recipe) => (
            <li key={recipe.id} className = { `recipe-item ${recipe.uses_expiring?.length ? 'uses-expiring': ''}`} >
              <button type="button" className = "recipe-open" onClick = {() => setSelectedId(recipe.id)}> 
                {recipe.thumbnail && (
                  <img
                    src = {recipe.thumbnail}
                    alt = ""
                    width = "120" 
                    height = "90"
                    loading = "lazy"
                    style = {{objectFit: `cover` }}
                    />
                )}
                <h3>
                  {recipe.name}
                </h3>
                {recipe.uses_expiring?.length > 0 && (
                  <span className = "pill use_soon"> 
                    Use soon: {recipe.uses_expiring.join(', ')} 
                  </span> 
                )}
                <p> Uses: {recipe.uses.join(', ')}</p>
              </button>
            </li>
          ))}
        </ul>
      )}
      {selectedId &&( 
        <RecipeDetail recipeId = {selectedId} onClose = {() => setSelectedId (null)} /> 
        
      )}
    </section>
  )
}
