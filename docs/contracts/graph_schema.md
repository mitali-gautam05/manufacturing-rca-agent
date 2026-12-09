# Graph schema (v0.1)

## Nodes
- Plant(id, name)
- Machine(id, model, type)
- Part(id, name, part_number)
- Supplier(id, name, contact)   # contact synthetic/fake
- Failure(id, mode, description)
- WorkOrder(id, date, action_taken)
- Document(id, title, type)     # citations ke liye

## Relationships
- (Plant)-[:HAS_MACHINE]->(Machine)
- (Machine)-[:USES_PART]->(Part)
- (Part)-[:SUPPLIED_BY]->(Supplier)
- (Machine)-[:HAD_FAILURE]->(Failure)
- (Failure)-[:INVOLVED_PART]->(Part)
- (WorkOrder)-[:FIXED]->(Failure)
- (Document)-[:MENTIONS]->(Machine|Part|Failure)

## Rule
Naam normalize hote hain: "CNC-07" == "CNC Machine 7" == "cnc7" -> Machine id "CNC-07".