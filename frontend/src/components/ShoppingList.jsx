export default function ShoppingList({entries = [] }){ 

    const list = Array.isArray(entries) ? entries : []
    return ( 
        <section className = "card" aria-labelledby= "shopping-title"> 
            <h2 id = "shopping-title"> Shopping List ({list.length}) </h2> 
            {list.length === 0 ? (
                <p className="empty"> 
                    Nothing to buy. Items you run out of will show up here automatically. 
                </p> 

            ) : ( 
                <ul className = "shopping-list"> 
                    {list.map((entry) => ( 
                        <li key = {entry.id}> 
                            <span>
                                <strong> {entry.name} </strong> 
                                {entry.unit ? ` (${entry.unit})` : ``}

                            </span>
                            {entry.source === 'auto' && <span className = "pill none"> Ran out </span>}
                        </li>
                    ))}
                </ul>

            )}
        </section>
    )
}