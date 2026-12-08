import { useEffect, useState} from 'react' 
import { recipeDetails } from "../api.js"

export default function RecipeDetail({ recipeId, onClose}) { 
    const [recipe, setRecipe] = useState(null)
    const [error, setError] = useState(" ")
    
    useEffect(() => { 
        let active = true
        setRecipe(null)
        setError('')
        recipeDetails(recipeId)
            .then((data) => active && setRecipe((data)))
            .catch((err) => active && setError(err.message))
        return () => {active = false} 

    }, [recipeId])

    //close with the escape key 
    useEffect(() => { 
        const onKey = (event) => event.key === `Escape` && onClose()
        window.addEventListener(`keydown`, onKey)
        return () => window.removeEventListener(`keydown`, onKey)

    }, [onClose])

    return (
        <div className = "modal-backdrop" onClick={onClose}> 
            <div
                className = "modal"
                role = "dialog"
                aria-modal = "true"
                aria-labelledby= "recipe-detail-title"
                onClick = {(event) => event.stopPropagation()}
            > 
                <button type = "button" className="modal-close" onClick={onClose} aria-label="Close"> 
                    x 
                </button> 

                {error && <p role = "alert"> {error}</p> } 
                {!recipe && !error && <p role = "status"> loading recipe ... </p> } 

                {recipe && (
                    <>
                        <h2 id = "recipe-detail-title"> {recipe.name}</h2> 
                        <p className = "recipe-meta"> 
                            {[recipe.area, recipe.category].filter(Boolean).join(' * ')}
                        
                        </p> 
                        {recipe.thumbnail && (
                            <img className = "recipe-detail-img" src={recipe.thumbnail} alt = "" /> 

                        )} 

                        <h3> 
                            Ingredients ({recipe.have_count ?? 0 } of {(recipe.ingredients || []).length} in your pantry ) 
                        </h3>
                        <ul className = "ingredient-list"> 
                            {(recipe.ingredients || []).map((ing) => ( 
                                <li key = {ing.name} className = {ing.have ? `have` : `need`}> 
                                    <span aria-hidden = "true" > {ing.have ? 'yes' : 'no' } </span> {' '}
                                        {ing.measure} {ing.name} 
                                    <span className = "visually-hidden"> 
                                        {ing.have ? ` (in your pantry)` : `( not in your pantry)`} 
                                    </span>
                                </li> 
                            ))} 
                        </ul>

                        <h3> Intructions </h3> 
                            { (recipe.intructions || '')
                                .split(/\r?\n/)
                                .filter((line) => line.trim())
                                .map((line, index) => ( 
                                    <p key = {index}> {line}</p>
                                ))}
                        
                        <p className = "recipe-links"> 
                            {recipe.youtube && ( 
                                <a href = {recipe.youtube} target = "_blank" rel = "noreferrer"> 
                                    Watch Video
                                </a> 
                                )}
                                {recipe.source && ( 
                                    <a href = {recipe.source} target = "_blank" rel = "noreferrer"> 
                                        Original recipe
                                    </a> 
                                )}
                        </p> 
    
                    </>
                )}
            </div>
        </div> 
    )
}