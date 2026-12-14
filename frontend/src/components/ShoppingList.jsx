import {useState} from 'react'
import { COMMON_ITEMS } from './suggestion.js'

export default function ShoppingList({entries = [], onAdd, onRemove, onPurchase }){ 

    const list = Array.isArray(entries) ? entries : []
    const [name, setName] = useState('')
    const [quantity, setQuantity] = useState(1)
    const [unit, setUnit] = useState('')
    const [error, setError] = useState('')
    const [saving, setSaving] = useState(false)
    const [buyingId, setBuyingId] = useState(null)

    async function handleSubmit(event) { 
        event.preventDefault()
        setSaving(true)
        setError('')
        try{
            await onAdd({name, quantity: Number(quantity), unit})
            setName('')
            setQuantity(1)
            setUnit('')
        } catch(err) { 
            setError(err.message)
        } finally { 
            setSaving(false)
        }
          
    }
    async function handleBought(entry) {
        setBuyingId(entry.id)
        try { 
            await onPurchase(entry)

        } finally { 
            setBuyingId(null)
        }
    }
    return ( 
        <section className = "card" aria-labelledby= "shopping-title"> 
            <h2 id = "shopping-title"> Shopping List ({list.length}) </h2> 

            <form className = "shopping-form" onSubmit = {handleSubmit}> 
                <label> 
                    <span className = "visually-hidden"> Item to buy </span> 
                    <input 
                        value = {name} 
                        onChange = {(e) => setName(e.target.value)} 
                        placeholder='Add Something to buy, e.g. Bread'
                        list="shopping-name-suggestions"
                        required
                    /> 
                    <datalist id="shopping-name-suggestions">
                        {COMMON_ITEMS.map((item) => <option key={item} value={item} />)}
                    </datalist>
                </label>
                <label> 
                    <span className="visually-hidden"> Quantity </span> 
                    <input 
                        type = "number"
                        min = "0.01"
                        step = "any"
                        value = {quantity} 
                        onChange={(e) => setQuantity(e.target.value)}
                    />
                </label>
                <label> 
                    <span className ="visually-hidden"> Unit </span> 
                    <input value = {unit} onChange={(e) => setUnit(e.target.value)} placeholder='unit' /> 
                </label>
                <button type = "submit" disabled = {saving}>
                    {saving ? 'Adding...' : 'Add' } 

                </button>
            </form>
            {error && <p className = "field-error" role ="alert"> {error} </p>}
            {list.length === 0 ? (
                <p className="empty"> 
                    Nothing to buy. Items you run out of will show up here automatically. 
                </p> 

            ) : ( 
                <ul className = "shopping-list"> 
                    {list.map((entry) => ( 
                        <li key = {entry.id}> 
                            <label className = "shoppint-check"> 
                                <input 
                                    type = "checkbox"
                                    checked = {false} 
                                    disabled = {buyingId === entry.id}
                                    onChange = {() => handleBought(entry)}
                                    aria-label = {`Bought ${entry.name}`}
                                /> 
                                <span> 
                                    <strong> {entry.name}</strong> 
                                    {` x ${entry.quantity}`} 
                                    {entry.unit ? ` ${entry.unit}` : ''} 
                                </span> 
                            </label>
                            <span className = "shopping-list__actions"> 

                                {entry.source === 'auto' && <span className = "pill none"> Ran out </span>}
                                <button 
                                    type = "button" 
                                    className = "danger"
                                    onClick = {() => onRemove(entry.id)}
                                    aria-label = { `Remove ${entry.name} from shopping list` } 
                                > 
                                    Remove
                                </button> 
                            </span> 
                        </li>
                    ))}
                </ul>

            )}
        </section>
    )
}