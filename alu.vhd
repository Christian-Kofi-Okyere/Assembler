-- The ALU circuit performs specified operations on srcA and srcB, storing
-- the result in dest while setting condition flags accordingly.

-- Below, the meaning of opcodes is defined within the case statement.

-- Condition Outputs:
-- cr(0): '1' if the result of the operation is 0
-- cr(1): '1' if there's a 2's complement overflow
-- cr(2): '1' if the result of the operation is negative
-- cr(3): '1' if the operation generated a carry of '1'

-- Note: and/or/xor operations are defined on std_logic_vectors. Therefore,
-- srcA and srcB signals may need conversion to std_logic_vectors, executing
-- the operation, and reconverting the result back to an unsigned value,
-- all achievable within a single expression.


entity alu is
  
  port (
    srcA : in  unsigned(15 downto 0);         -- input A
    srcB : in  unsigned(15 downto 0);         -- input B
    op   : in  std_logic_vector(2 downto 0);  -- operation
    cr   : out std_logic_vector(3 downto 0);  -- condition outputs
    dest : out unsigned(15 downto 0));        -- output value

end alu;

architecture test of alu is

  -- tdest holds the result and captures the carry bit in location 16.
  signal tdest : unsigned(16 downto 0);  
  
  -- Even if the carry is shifted out to the right side of the number (position -1)
  -- (e.g., in a shift or rotate operation), it's placed into index 16 for easy
  -- setting of the condition flag in case of a carry out.
  
begin  -- test
  
  process (srcA, srcB, op)
  begin  -- process
    case op is
      when "000" =>        -- addition: tdest = srcA + srcB
        tdest <= ((srcA(15) & srcA) + (srcB(15) &srcB));
      when "001" =>        -- subtraction: tdest = srcA - srcB
        tdest <= ((srcA(15) & srcA) - (srcB(15) & srcB));
      when "010" =>        -- and: tdest = srcA and srcB
        tdest <= '0' & unsigned(std_logic_vector(srcA) and std_logic_vector(srcB));
      when "011" =>        -- or: tdest = srcA or srcB
        tdest <= '0' & unsigned(std_logic_vector(srcA) or std_logic_vector(srcB));
      when "100" =>        -- xor: tdest = srcA xor srcB
        tdest <= '0' & unsigned(std_logic_vector(srcA) xor std_logic_vector(srcB));
      when "101" =>        -- shift: tdest = srcA shifted left arithmetic by one if srcB(0) is 0, otherwise right
        if srcB(0) = '0' then
          tdest(16 downto 1) <= srcA(15 downto 0);
          tdest(0) <= '0';
        else
          tdest(15 downto 0) <= srcA(15) & srcA(15 downto 1);
          tdest(16) <= '0';
        end if;
      when "110" =>        -- rotate: tdest = srcA rotated left by one if srcB(0) is 0, otherwise right
        if srcB(0) = '0' then
          tdest(16 downto 1) <= srcA(15 downto 0);
          tdest(0) <= srcA(15);
        else
          tdest(15 downto 0) <= srcA(0) & srcA(15 downto 1);
          tdest(16) <= srcA(0);
        end if;
      when "111" =>        -- pass: tdest = srcA
        tdest <= "0" & srcA;
      when others =>
        null;
    end case;
  end process;

  -- Connect the low 16 bits of tdest to dest here
  dest <= tdest(15 downto 0);

  -- Set the four CR output bits here
  cr(0) <= '1' when tdest(15 downto 0) = x"0000" else '0'; -- Zero
  cr(1) <= '1' when (op = "000" or op = "001") and srcA(15) = srcB(15) and srcA(15) /= tdest(15) else '0'; -- Arithmetic overflow
  cr(2) <= '1' when tdest(15) = '1' else '0'; -- Negative
  cr(3) <= '1' when tdest(16) = '1' else '0'; -- Carry out

end test;
