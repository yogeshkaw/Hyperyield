use multiversx_sc_scenario::*;

fn world() -> ScenarioWorld {
    let mut blockchain = ScenarioWorld::new();
    blockchain.register_contract("mxsc:output/agent-permissions.mxsc.json", agent_permissions::ContractBuilder);
    blockchain
}

#[test]
fn grant_permission_test() {
    let mut world = world();

    world
        .start_trace()
        .set_state_step(
            SetStateStep::new()
                .put_account("address:owner", Account::new().nonce(1).balance("1,000,000"))
                .new_address("address:owner", 1, "sc:agent-permissions"),
        )
        .sc_deploy(
            ScDeployStep::new()
                .from("address:owner")
                .contract_code("mxsc:output/agent-permissions.mxsc.json", &[])
                .call(agent_permissions::contract_obj::<ContractObjBuilder>().init()),
        )
        .sc_call(
            ScCallStep::new()
                .from("address:owner")
                .to("sc:agent-permissions")
                .call(agent_permissions::contract_obj::<ContractObjBuilder>().grant_permission(
                    managed_buffer!(b"agent_550e8400"),
                    managed_buffer!(b"vc:hyperyield:123"),
                    managed_buffer!(b"{\"@context\":[\"https://www.w3.org/2018/credentials/v1\"]}"),
                    managed_biguint!(100_000_000u64), // 100 EGLD max trade
                    managed_biguint!(5_000_000_000u64), // 5000 EGLD daily volume
                    100u64,  // 1% max slippage
                    500u64,  // 5% stop loss
                    100u64,  // 1x leverage
                    86400u64, // 24 hours
                ))
                .expect(TxExpect::ok().result("1")),
        );
}

#[test]
fn validate_permission_test() {
    let mut world = world();

    world
        .start_trace()
        .set_state_step(
            SetStateStep::new()
                .put_account("address:owner", Account::new().nonce(1).balance("1,000,000"))
                .new_address("address:owner", 1, "sc:agent-permissions"),
        )
        .sc_deploy(
            ScDeployStep::new()
                .from("address:owner")
                .contract_code("mxsc:output/agent-permissions.mxsc.json", &[])
                .call(agent_permissions::contract_obj::<ContractObjBuilder>().init()),
        )
        .sc_call(
            ScCallStep::new()
                .from("address:owner")
                .to("sc:agent-permissions")
                .call(agent_permissions::contract_obj::<ContractObjBuilder>().grant_permission(
                    managed_buffer!(b"agent_550e8400"),
                    managed_buffer!(b"vc:hyperyield:123"),
                    managed_buffer!(b"{}"),
                    managed_biguint!(100_000_000u64),
                    managed_biguint!(5_000_000_000u64),
                    100u64,
                    500u64,
                    100u64,
                    86400u64,
                )),
        )
        .sc_query(
            ScQueryStep::new()
                .to("sc:agent-permissions")
                .call(agent_permissions::contract_obj::<ContractObjBuilder>().validate_permission(
                    1u64,
                    managed_biguint!(50_000_000u64), // 50 EGLD trade
                ))
                .expect(TxExpect::ok().result("1")), // Should be valid
        );
}

#[test]
fn revoke_permission_test() {
    let mut world = world();

    world
        .start_trace()
        .set_state_step(
            SetStateStep::new()
                .put_account("address:owner", Account::new().nonce(1).balance("1,000,000"))
                .new_address("address:owner", 1, "sc:agent-permissions"),
        )
        .sc_deploy(
            ScDeployStep::new()
                .from("address:owner")
                .contract_code("mxsc:output/agent-permissions.mxsc.json", &[])
                .call(agent_permissions::contract_obj::<ContractObjBuilder>().init()),
        )
        .sc_call(
            ScCallStep::new()
                .from("address:owner")
                .to("sc:agent-permissions")
                .call(agent_permissions::contract_obj::<ContractObjBuilder>().grant_permission(
                    managed_buffer!(b"agent_550e8400"),
                    managed_buffer!(b"vc:hyperyield:123"),
                    managed_buffer!(b"{}"),
                    managed_biguint!(100_000_000u64),
                    managed_biguint!(5_000_000_000u64),
                    100u64,
                    500u64,
                    100u64,
                    86400u64,
                )),
        )
        .sc_call(
            ScCallStep::new()
                .from("address:owner")
                .to("sc:agent-permissions")
                .call(agent_permissions::contract_obj::<ContractObjBuilder>().revoke_permission(1u64))
                .expect(TxExpect::ok()),
        );
}
