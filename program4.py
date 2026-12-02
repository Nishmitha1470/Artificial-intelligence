def vacuum_agent(location, status_A, status_B):
    if location == 'A' and status_A == 'Dirty':
        return 'SUCK'
    elif location == 'B' and status_B == 'Dirty':
        return 'SUCK'
    elif status_A == 'Dirty':
        return 'LEFT'
    elif status_B == 'Dirty':
        return 'RIGHT'
    else:
        return 'NO-OP'

def vacuum_simulation(location, status_A, status_B):
    while True:
        action = vacuum_agent(location, status_A, status_B)
        if action == 'NO-OP':
            print(f"Action: {action}")
            break
        
        if action == 'SUCK' and location == 'A':
            status_A = 'Clean'
        elif action == 'SUCK' and location == 'B':
            status_B = 'Clean'
        elif action == 'LEFT':
            location = 'A'
        elif action == 'RIGHT':
            location = 'B'
            
        print(f"Action: {action} | Location: {location}, Room A: {status_A}, Room B: {status_B}")
        
    print(f"Final State -> Location: {location}, Room A: {status_A}, Room B: {status_B}")

def main():
    location = input("Initial Location: ").strip().upper()
    status_A = input("Room A: ").strip().capitalize()
    status_B = input("Room B: ").strip().capitalize()
    vacuum_simulation(location, status_A, status_B)

if __name__ == "__main__":
    main()
