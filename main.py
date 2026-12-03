"""Console-only setup check. Example values are not final game rules."""


def main():
    money = 200
    solar_plants = 0
    solar_cost = 20
    print("Energy Game - setup check")
    print(f"Starting money: ${money}")
    if money >= solar_cost:
        money -= solar_cost
        solar_plants += 1
        print("Built one solar plant.")
    print(f"Remaining money: ${money}")
    print(f"Solar plants: {solar_plants}")


if __name__ == "__main__":
    main()
