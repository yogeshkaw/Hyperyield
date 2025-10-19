#![no_std]

multiversx_sc::imports!();
multiversx_sc::derive_imports!();

/// Agent Permission Smart Contract for HyperYield
///
/// This contract manages verifiable credentials for AI agents
/// with financial limits and risk parameters on the MultiversX blockchain.
#[multiversx_sc::contract]
pub trait AgentPermissions {
    #[init]
    fn init(&self) {
        // Initialize contract
        self.total_permissions().set(0u64);
    }

    #[upgrade]
    fn upgrade(&self) {}

    // ========== PERMISSION MANAGEMENT ==========

    /// Grant permission to an agent with verifiable credential
    #[endpoint(grantPermission)]
    fn grant_permission(
        &self,
        agent_id: ManagedBuffer,
        credential_id: ManagedBuffer,
        credential_data: ManagedBuffer,
        max_trade_size: BigUint,
        max_daily_volume: BigUint,
        max_slippage: u64,  // Basis points (e.g., 100 = 1%)
        stop_loss: u64,     // Basis points
        max_leverage: u64,  // Scaled by 100 (e.g., 150 = 1.5x)
        duration_seconds: u64,
    ) -> u64 {
        let caller = self.blockchain().get_caller();
        let current_timestamp = self.blockchain().get_block_timestamp();
        let expires_at = current_timestamp + duration_seconds;

        // Get next permission ID
        let permission_id = self.total_permissions().get() + 1;

        // Create permission record
        let permission = Permission {
            id: permission_id,
            user_address: caller.clone(),
            agent_id: agent_id.clone(),
            credential_id: credential_id.clone(),
            credential_data,
            max_trade_size: max_trade_size.clone(),
            max_daily_volume: max_daily_volume.clone(),
            max_slippage,
            stop_loss,
            max_leverage,
            granted_at: current_timestamp,
            expires_at,
            revoked: false,
            revoked_at: 0u64,
            daily_volume_used: BigUint::zero(),
            last_volume_reset: current_timestamp,
        };

        // Store permission
        self.permissions(permission_id).set(&permission);

        // Index by user
        self.user_permissions(&caller).insert(permission_id);

        // Index by agent
        self.agent_permissions(&agent_id).insert(permission_id);

        // Update total count
        self.total_permissions().set(permission_id);

        // Emit event
        self.permission_granted_event(
            permission_id,
            &caller,
            &agent_id,
            &credential_id,
            current_timestamp,
            expires_at,
        );

        permission_id
    }

    /// Revoke a permission
    #[endpoint(revokePermission)]
    fn revoke_permission(&self, permission_id: u64) {
        let caller = self.blockchain().get_caller();

        require!(
            !self.permissions(permission_id).is_empty(),
            "Permission does not exist"
        );

        let mut permission = self.permissions(permission_id).get();

        require!(
            permission.user_address == caller,
            "Only permission owner can revoke"
        );

        require!(
            !permission.revoked,
            "Permission already revoked"
        );

        // Mark as revoked
        permission.revoked = true;
        permission.revoked_at = self.blockchain().get_block_timestamp();

        self.permissions(permission_id).set(&permission);

        // Emit event
        self.permission_revoked_event(
            permission_id,
            &permission.agent_id,
            permission.revoked_at,
        );
    }

    /// Validate if a permission is active and within limits
    #[endpoint(validatePermission)]
    fn validate_permission(
        &self,
        permission_id: u64,
        trade_amount: BigUint,
    ) -> bool {
        if self.permissions(permission_id).is_empty() {
            return false;
        }

        let mut permission = self.permissions(permission_id).get();
        let current_timestamp = self.blockchain().get_block_timestamp();

        // Check if revoked
        if permission.revoked {
            return false;
        }

        // Check if expired
        if current_timestamp >= permission.expires_at {
            return false;
        }

        // Check trade size limit
        if trade_amount > permission.max_trade_size {
            return false;
        }

        // Reset daily volume if needed (24 hours)
        if current_timestamp >= permission.last_volume_reset + 86400 {
            permission.daily_volume_used = BigUint::zero();
            permission.last_volume_reset = current_timestamp;
        }

        // Check daily volume limit
        let new_daily_volume = &permission.daily_volume_used + &trade_amount;
        if new_daily_volume > permission.max_daily_volume {
            return false;
        }

        // Update daily volume
        permission.daily_volume_used = new_daily_volume;
        self.permissions(permission_id).set(&permission);

        true
    }

    // ========== QUERIES ==========

    #[view(getPermission)]
    fn get_permission(&self, permission_id: u64) -> OptionalValue<Permission<Self::Api>> {
        if self.permissions(permission_id).is_empty() {
            OptionalValue::None
        } else {
            OptionalValue::Some(self.permissions(permission_id).get())
        }
    }

    #[view(getUserPermissions)]
    fn get_user_permissions(&self, user_address: ManagedAddress) -> MultiValueEncoded<u64> {
        let mut result = MultiValueEncoded::new();
        for permission_id in self.user_permissions(&user_address).iter() {
            result.push(permission_id);
        }
        result
    }

    #[view(getAgentPermissions)]
    fn get_agent_permissions(&self, agent_id: ManagedBuffer) -> MultiValueEncoded<u64> {
        let mut result = MultiValueEncoded::new();
        for permission_id in self.agent_permissions(&agent_id).iter() {
            result.push(permission_id);
        }
        result
    }

    #[view(getTotalPermissions)]
    fn get_total_permissions(&self) -> u64 {
        self.total_permissions().get()
    }

    // ========== EVENTS ==========

    #[event("permissionGranted")]
    fn permission_granted_event(
        &self,
        #[indexed] permission_id: u64,
        #[indexed] user_address: &ManagedAddress,
        #[indexed] agent_id: &ManagedBuffer,
        #[indexed] credential_id: &ManagedBuffer,
        #[indexed] granted_at: u64,
        expires_at: u64,  // Only 1 non-indexed parameter allowed in 0.62
    );

    #[event("permissionRevoked")]
    fn permission_revoked_event(
        &self,
        #[indexed] permission_id: u64,
        #[indexed] agent_id: &ManagedBuffer,
        revoked_at: u64,  // Only 1 non-indexed parameter allowed in 0.62
    );

    // ========== STORAGE ==========

    /// Total number of permissions created
    #[storage_mapper("totalPermissions")]
    fn total_permissions(&self) -> SingleValueMapper<u64>;

    /// Permission by ID
    #[storage_mapper("permissions")]
    fn permissions(&self, permission_id: u64) -> SingleValueMapper<Permission<Self::Api>>;

    /// Permissions by user address
    #[storage_mapper("userPermissions")]
    fn user_permissions(&self, user_address: &ManagedAddress) -> UnorderedSetMapper<u64>;

    /// Permissions by agent ID
    #[storage_mapper("agentPermissions")]
    fn agent_permissions(&self, agent_id: &ManagedBuffer) -> UnorderedSetMapper<u64>;
}

// ========== DATA STRUCTURES ==========

#[type_abi]
#[derive(TopEncode, TopDecode, NestedEncode, NestedDecode, ManagedVecItem)]
pub struct Permission<M: ManagedTypeApi> {
    pub id: u64,
    pub user_address: ManagedAddress<M>,
    pub agent_id: ManagedBuffer<M>,
    pub credential_id: ManagedBuffer<M>,
    pub credential_data: ManagedBuffer<M>,
    pub max_trade_size: BigUint<M>,
    pub max_daily_volume: BigUint<M>,
    pub max_slippage: u64,
    pub stop_loss: u64,
    pub max_leverage: u64,
    pub granted_at: u64,
    pub expires_at: u64,
    pub revoked: bool,
    pub revoked_at: u64,
    pub daily_volume_used: BigUint<M>,
    pub last_volume_reset: u64,
}
