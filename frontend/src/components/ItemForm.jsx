import { useState } from 'react'
import { COMMON_ITEMS, COMMON_UNITS } from './suggestions.js'

function ItemForm({
  categories = [],
  initial,
  onSave,
  onCancel,
  isSubmitting = false,
  error,
}) {
  const [form, setForm] = useState({
    name: initial?.name ?? '',
    quantity: initial?.quantity ?? 1,
    unit: initial?.unit ?? '',
    category: initial?.category ?? categories[0] ?? 'other',
    expiration_date: initial?.expiration_date ?? '',
    low_stock_threshold: initial?.low_stock_threshold ?? '',
  })

  function handleChange(event) {
    const { name, value } = event.target
    setForm((currentForm) => ({ ...currentForm, [name]: value }))
  }

  function handleSubmit(event) {
    event.preventDefault()
    onSave({
      ...form,
      quantity: Number(form.quantity),
      unit: form.unit.trim() || null,
      expiration_date: form.expiration_date || null,
      low_stock_threshold: '' ? null: Number(form.low_stock_threshold),
    })
  }

  return (
    <form className="item-form" onSubmit={handleSubmit}>
      <label>
        Name
        <input
          name="name"
          value={form.name}
          onChange={handleChange}
          maxLength={120}
          list = "item-name-suggestions"
          placeholder = "e.g. Milk, Chicken, Rice"
          required
        />
        <datalist id = "item-name-suggestions"> 
          {COMMON_ITEMS.map((item) => (
            <option key = {item} value = {item} /> 

          ))}
        </datalist>
        <span className = "field-hint"> 
          Keep it simple, like "Milk", so recipe suggestions can find it 
        </span> 
      </label>

      <label>
        Quantity
        <input
          name="quantity"
          type="number"
          value={form.quantity}
          onChange={handleChange}
          min="0"
          step="any"
          required
        />
      </label>
      
      <label> 
        Low stock at
        <input
          name = "low_stock_threshold"
          type = "number"
          value = {form.low_stock_threshold} 
          onChange = {handleChange}
          min = "0"
          step = "any"
          placeholder = "optional, e.g. 2"
        />
        <span className = "field-hint"> Added to your shopping list when quantity drops to this </span> 
      </label>

      <label>
        Unit
        <input
          name="unit"
          value={form.unit}
          onChange={handleChange}
          maxLength={30}
          list = "item-unit-suggestions"
          placeholder = "e.g. gal, lb, carton"
        />
        <datalist id = "item-unit-suggestions"> 
          {COMMON_UNITS.map((unit) => (
            <option key = {unit} value = {unit} /> 
        
          ))}
        </datalist>
        <span className="field-hint">Optional. How you count it: bag, lb, carton...</span>
      </label>

      <label>
        Category
        <select name="category" value={form.category} onChange={handleChange}>
          {categories.map((category) => (
            <option key={category} value={category}>
              {category[0].toUpperCase() + category.slice(1)}
            </option>
          ))}
        </select>
      </label>

      <label>
        Expiration date
        <input
          name="expiration_date"
          type="date"
          value={form.expiration_date}
          onChange={handleChange}
        />
      </label>

      {error && <p role="alert">{error}</p>}

      <div className="item-form__actions">
        <button type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Saving...' : initial ? 'Save changes' : 'Add item'}
        </button>
        {onCancel && (
          <button type="button" onClick={onCancel} disabled={isSubmitting}>
            Cancel
          </button>
        )}
      </div>
    </form>
  )
}

export default ItemForm
